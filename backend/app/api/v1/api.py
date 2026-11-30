"""
VEXORPH API Router — v1 (Open Source Sürüm)
Kullanıcı API anahtarları doğrudan istemci/yapılandırma üzerinden yönetilir.
"""
import os
import sys
import json
import time
import secrets
import ipaddress
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, Request, Query
from fastapi.responses import StreamingResponse
from sqlmodel import Session, select
from pydantic import BaseModel
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))

from app.db.models import get_session, Chat, ChatMessage
from app.schemas.pydantic_models import (
    QueryRequest, QueryResponse, SettingsRequest, TeamRequest, MPDERequest,
    ChatCreate, ChatUpdate, ChatOut, ChatListItem, ChatMessageOut
)

from logging_config import logger
from config import get_available_models, has_any_api_key
from router import route_query
from llm_manager import call_target_llm, stream_target_llm
from cost_tracker import cost_tracker
from performance_tracker import performance_tracker

api_router = APIRouter(tags=["v1"])


# ── Security helpers ──────────────────────────────────────────────────────────

_ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "").strip()
try:
    _RATE_LIMIT = int(os.getenv("RATE_LIMIT_PER_MINUTE", "30"))
except ValueError:
    _RATE_LIMIT = 30
_rate_buckets: Dict[str, List[float]] = {}


def _client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def _is_loopback(ip: str) -> bool:
    try:
        return ipaddress.ip_address(ip).is_loopback
    except ValueError:
        return False


def require_admin(request: Request) -> None:
    """Protect state-changing settings calls.

    With ADMIN_TOKEN set, the X-Admin-Token header must match. Without it,
    only loopback clients may change settings (local development).
    """
    if _ADMIN_TOKEN:
        provided = request.headers.get("x-admin-token", "")
        if not secrets.compare_digest(provided, _ADMIN_TOKEN):
            raise HTTPException(status_code=401, detail="Geçersiz yönetici belirteci")
        return
    # Use the real peer address here (not X-Forwarded-For, which is spoofable).
    peer = request.client.host if request.client else "unknown"
    if not _is_loopback(peer):
        raise HTTPException(
            status_code=403,
            detail="ADMIN_TOKEN tanımlı değil; uzaktan ayar değişikliği reddedildi",
        )


def rate_limit(request: Request) -> None:
    if _RATE_LIMIT <= 0:
        return
    now = time.time()
    key = f"{_client_ip(request)}:{request.url.path}"
    if len(_rate_buckets) > 10000:
        _rate_buckets.clear()
    bucket = _rate_buckets.setdefault(key, [])
    bucket[:] = [t for t in bucket if now - t < 60]
    if len(bucket) >= _RATE_LIMIT:
        raise HTTPException(
            status_code=429,
            detail="Çok fazla istek; lütfen bir dakika sonra tekrar deneyin",
        )
    bucket.append(now)


def _require_session_uuid(session_uuid: Optional[str]) -> str:
    value = (session_uuid or "").strip()
    if not value:
        raise HTTPException(status_code=400, detail="session_uuid zorunludur")
    return value


def _sse(payload: Dict[str, Any]) -> str:
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"


def _messages_to_chatml(req: QueryRequest) -> List[Dict[str, Any]]:
    if req.messages:
        return [{"role": m.role, "content": m.content if m.content else ""} for m in req.messages]
    if req.message:
        return [{"role": "user", "content": req.message}]
    raise HTTPException(status_code=400, detail="Either 'messages' or 'message' is required")


# ── Models ────────────────────────────────────────────────────────────────────

@api_router.get("/models")
async def list_models():
    models = get_available_models()
    return {"models": [m.model_dump() for m in models]}


# ── Query / Chat ──────────────────────────────────────────────────────────────

@api_router.post("/query")
async def run_query(
    req: QueryRequest,
    _rate: None = Depends(rate_limit),
    _: Session = Depends(get_session)
):
    try:
        if not has_any_api_key():
            raise HTTPException(status_code=400, detail="Lütfen Ayarlar sayfasından API Key girin.")

        messages = _messages_to_chatml(req)
        last_user_msg = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")

        router_result = await route_query(
            query=last_user_msg,
            history=[m for m in messages if m["role"] != "system"],
            cost_sensitivity=req.cost_preference,
            router_model=req.router_model
        )

        selected_model_id = req.respondent_model or router_result["selected_model_id"]

        llm_messages = list(messages)
        if router_result.get("optimized_query") and router_result["optimized_query"].strip():
            for i in range(len(llm_messages) - 1, -1, -1):
                if llm_messages[i]["role"] == "user":
                    llm_messages[i]["content"] = router_result["optimized_query"]
                    break

        if req.stream:
            async def event_stream():
                try:
                    async for event in stream_target_llm(selected_model_id, llm_messages):
                        if event.get("error"):
                            err_detail = str(event["error"])
                            logger.warning(f"LLM streaming error: {err_detail}")
                            if "api key" in err_detail.lower():
                                yield _sse({"error": "Lütfen Ayarlar sayfasından API Key girin."})
                            else:
                                yield _sse({"error": "Model sağlayıcısı isteği başarısız oldu"})
                            return
                        event["router_used"] = router_result.get("router_used", "unknown")
                        event["thinking"] = router_result.get("thinking", "")
                        event["optimized_query"] = router_result.get(
                            "optimized_query", last_user_msg
                        )
                        event["from_cache"] = event.get("from_cache", False) or router_result.get(
                            "from_cache", False
                        )
                        yield _sse(event)
                except Exception:
                    logger.exception("Streaming query endpoint error")
                    yield _sse({"error": "Sorgu işlenirken bir hata oluştu"})

            return StreamingResponse(
                event_stream(),
                media_type="text/event-stream",
                headers={
                    "Cache-Control": "no-cache",
                    "X-Accel-Buffering": "no",
                },
            )

        llm_result = await call_target_llm(selected_model_id, llm_messages)

        # Hata kontrolü
        if llm_result.get("error"):
            err_detail = str(llm_result["error"])
            logger.warning(f"LLM provider error: {err_detail}")
            if "api key" in err_detail.lower():
                raise HTTPException(status_code=400, detail="Lütfen Ayarlar sayfasından API Key girin.")
            raise HTTPException(status_code=502, detail="Model sağlayıcısı isteği başarısız oldu")

        # call_target_llm ZATEN "output" ve "usage" alanlarını doldurarak döner
        # (response_obj beklemeye gerek yok — call_target_llm içinde unpack edilmiş bile)
        output = llm_result.get("output", "")
        raw_usage = llm_result.get("usage", {}) or {}
        # usage içinde litellm'ın özel wrapper sınıfları olabilir, sadece temel sayıları al
        usage = {
            "prompt_tokens": int(raw_usage.get("prompt_tokens", 0) or 0),
            "completion_tokens": int(raw_usage.get("completion_tokens", 0) or 0),
            "total_tokens": int(raw_usage.get("total_tokens", 0) or 0),
        }
        llm_warnings = llm_result.get("technical_warnings", "")

        all_warnings = "\n".join(
            filter(None, [router_result.get("technical_warnings", ""), llm_warnings])
        )

        return QueryResponse(
            thinking=router_result.get("thinking", ""),
            selected_model=llm_result.get("model_used", selected_model_id),
            router_used=router_result.get("router_used", "unknown"),
            optimized_query=router_result.get("optimized_query", last_user_msg),
            output=output,
            usage=usage,
            warnings=all_warnings,
            cost_info=llm_result.get("cost_info", {"mode": "free"}),
            from_cache=router_result.get("from_cache", False) or llm_result.get("from_cache", False)
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"🔥 Query endpoint error: {e}")
        raise HTTPException(status_code=500, detail="Sorgu işlenirken bir hata oluştu")


# ── Settings (API Keys) ───────────────────────────────────────────────────────

class SettingsResponse(BaseModel):
    api_keys: Dict[str, str]
    mode: str = "free"

def _save_keys_to_env_file(to_save: Dict[str, str]) -> bool:
    env_paths = [
        "/app/.env",
        os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.env")),
        os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.env")),
    ]
    target_path = None
    for p in env_paths:
        if os.path.exists(p):
            target_path = p
            break
    if not target_path:
        target_path = "/app/.env"

    try:
        lines = []
        if os.path.exists(target_path):
            with open(target_path, "r", encoding="utf-8") as f:
                lines = f.readlines()

        updated_keys = set()
        new_lines = []
        for line in lines:
            stripped = line.strip()
            matched = False
            for k, v in to_save.items():
                if stripped.startswith(f"{k}="):
                    new_lines.append(f"{k}={v}\n")
                    updated_keys.add(k)
                    matched = True
                    break
            if not matched:
                new_lines.append(line)

        for k, v in to_save.items():
            if k not in updated_keys:
                new_lines.append(f"{k}={v}\n")

        with open(target_path, "w", encoding="utf-8") as f:
            f.writelines(new_lines)
        logger.info(f"✅ API keys saved to env file at {target_path}")
        return True
    except Exception as e:
        logger.error(f"❌ Failed writing keys to .env: {e}")
        return False


@api_router.get("/settings")
async def get_settings():
    env_map = {
        "OPENAI_API_KEY": "openai_api_key",
        "ANTHROPIC_API_KEY": "anthropic_api_key",
        "GEMINI_API_KEY": "gemini_api_key",
        "DEEPSEEK_API_KEY": "deepseek_api_key",
        "GROQ_API_KEY": "groq_api_key",
    }
    masked = {}
    for env_key, resp_key in env_map.items():
        val = os.getenv(env_key, "").strip()
        if not val and env_key == "GEMINI_API_KEY":
            val = (os.getenv("GOOGLE_GEMINI_API_KEY", "") or os.getenv("GOOGLE_API_KEY", "")).strip()
        if val:
            masked[resp_key] = "••••"
        else:
            masked[resp_key] = ""
    return SettingsResponse(api_keys=masked, mode="open_source")


@api_router.post("/settings")
async def update_settings(
    req: SettingsRequest,
    _admin: None = Depends(require_admin),
    _rate: None = Depends(rate_limit),
):
    updated = []
    key_mappings = {
        "gemini_api_key": ["GEMINI_API_KEY", "GOOGLE_GEMINI_API_KEY", "GOOGLE_API_KEY"],
        "anthropic_api_key": ["ANTHROPIC_API_KEY"],
        "openai_api_key": ["OPENAI_API_KEY"],
        "deepseek_api_key": ["DEEPSEEK_API_KEY"],
        "groq_api_key": ["GROQ_API_KEY"],
    }
    to_save_env = {}
    for field_name, env_vars in key_mappings.items():
        val = getattr(req, field_name, None)
        if val is None:
            continue
        clean_val = val.strip()
        if not clean_val:
            continue
        if any(ch in clean_val for ch in ("\r", "\n", "\x00")) or len(clean_val) > 4096:
            raise HTTPException(status_code=400, detail=f"{field_name} geçersiz karakter içeriyor")
        for env_var in env_vars:
            os.environ[env_var] = clean_val
            to_save_env[env_var] = clean_val
        updated.append(env_vars[0])

    persisted = _save_keys_to_env_file(to_save_env) if to_save_env else True

    logger.info(f"⚙️ API Keys updated & persisted: {', '.join(updated) if updated else 'none'}")
    return {
        "ok": True,
        "updated": updated,
        "persisted": persisted,
        "restart_required": bool(updated),
        "mode": "open_source",
    }


# ── Stats ─────────────────────────────────────────────────────────────────────

@api_router.get("/stats")
async def get_stats():
    return {
        "mode": "open_source",
        "cost": cost_tracker.get_session_stats(),
        "performance": performance_tracker.get_all_stats()
    }


# ── Team / Orchestrator ───────────────────────────────────────────────────────

@api_router.post("/cluster/run")
async def cluster_run(
    req: MPDERequest,
    _rate: None = Depends(rate_limit),
    session: Session = Depends(get_session)
):
    if not has_any_api_key():
        raise HTTPException(status_code=400, detail="Lütfen Ayarlar (Settings) sayfasından en az bir geçerli API Key girin.")
    try:
        from cluster_orchestrator import run_mpde
        result = await run_mpde(
            project=req.project or req.project_goal or "Vexorph",
            goal=req.goal or req.project_goal,
            parsing_model=req.parsing_model,
            presentation_model=req.presentation_model,
            agent_model=req.agent_model,
            use_semantic_cache=req.use_semantic_cache,
            images=req.images,
            global_agent_role=req.global_agent_role,
        )
        if result and result.get("final") and (req.session_uuid or "").strip():
            p_name = req.project or req.project_goal or "Vexorph"
            g_desc = req.goal or req.project_goal or ""
            chat_title = f"[Cluster] {p_name}: {g_desc[:30]}"
            chat = Chat(
                title=chat_title,
                summary=f"Cluster: {g_desc[:50]}",
                session_uuid=req.session_uuid or "",
                selected_model=req.agent_model or "Cluster Router",
                router_logic="cluster",
                messages_count=2,
                is_pinned=False,
                is_archived=False,
            )
            session.add(chat)
            session.commit()
            session.refresh(chat)

            m1 = ChatMessage(
                chat_id=chat.id,
                role="user",
                content=f"**Proje:** {p_name}\n**Hedef:** {g_desc}",
                order_index=0,
            )
            m2 = ChatMessage(
                chat_id=chat.id,
                role="assistant",
                content=result.get("final", ""),
                meta_model=req.presentation_model or "Cluster Model",
                meta_router="cluster",
                order_index=1,
            )
            session.add(m1)
            session.add(m2)
            session.commit()
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Cluster orchestrator error: {e}")
        raise HTTPException(status_code=500, detail="Cluster çalıştırılırken bir hata oluştu")


@api_router.post("/team/run")
async def team_run(
    req: TeamRequest,
    _rate: None = Depends(rate_limit),
    session: Session = Depends(get_session)
):
    if not has_any_api_key():
        raise HTTPException(status_code=400, detail="Lütfen Ayarlar (Settings) sayfasından en az bir geçerli API Key girin.")
    try:
        from team_orchestrator import run_team
        result = await run_team(req.model_dump())
        if result and result.get("final_output") and (req.session_uuid or "").strip():
            task_desc = ""
            if req.tasks and len(req.tasks) > 0:
                task_desc = req.tasks[0].description
            chat_title = f"[Team] {task_desc[:35] if task_desc else 'Ekip Çalışması'}"
            chat = Chat(
                title=chat_title,
                summary=f"Team: {task_desc[:50]}",
                session_uuid=req.session_uuid or "",
                selected_model="Team Orchestrator",
                router_logic="team",
                messages_count=2,
                is_pinned=False,
                is_archived=False,
            )
            session.add(chat)
            session.commit()
            session.refresh(chat)

            m1 = ChatMessage(
                chat_id=chat.id,
                role="user",
                content=f"**Ekip Görevi:** {task_desc}",
                order_index=0,
            )
            m2 = ChatMessage(
                chat_id=chat.id,
                role="assistant",
                content=result.get("final_output", ""),
                meta_model="Team Orchestrator",
                meta_router="team",
                order_index=1,
            )
            session.add(m1)
            session.add(m2)
            session.commit()
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Team orchestrator error: {e}")
        raise HTTPException(status_code=500, detail="Team çalıştırılırken bir hata oluştu")


# ── Helpers (Chat) ────────────────────────────────────────────────────

def _msg_to_pydantic(msg: ChatMessage) -> ChatMessageOut:
    usage = {}
    try:
        usage = json.loads(msg.meta_usage_json or "{}")
    except Exception:
        usage = {}
    return ChatMessageOut(
        id=msg.id,
        role=msg.role,
        content=msg.content or "",
        warnings=msg.warnings or "",
        meta_model=msg.meta_model or "",
        meta_router=msg.meta_router or "",
        meta_from_cache=bool(msg.meta_from_cache),
        meta_usage=usage,
        is_error=bool(msg.is_error),
        order_index=msg.order_index or 0,
        created_at=msg.created_at,
    )


def _chat_to_listitem(chat: Chat) -> ChatListItem:
    return ChatListItem(
        id=chat.id,
        title=chat.title or "Yeni Sohbet",
        summary=chat.summary or "",
        selected_model=chat.selected_model or "",
        router_logic=chat.router_logic or "balanced",
        messages_count=chat.messages_count or 0,
        is_pinned=bool(chat.is_pinned),
        is_archived=bool(chat.is_archived),
        created_at=chat.created_at,
        updated_at=chat.updated_at,
    )


def _chat_to_out(chat: Chat, session: Session, include_messages: bool = True) -> ChatOut:
    messages: List[ChatMessageOut] = []
    if include_messages:
        rows = session.exec(
            select(ChatMessage)
            .where(ChatMessage.chat_id == chat.id)
            .order_by(ChatMessage.order_index.asc(), ChatMessage.id.asc())
        ).all()
        messages = [_msg_to_pydantic(m) for m in rows]
    return ChatOut(
        id=chat.id,
        title=chat.title or "Yeni Sohbet",
        summary=chat.summary or "",
        user_id=chat.user_id,
        session_uuid=chat.session_uuid or "",
        selected_model=chat.selected_model or "",
        router_logic=chat.router_logic or "balanced",
        messages_count=chat.messages_count or 0,
        is_pinned=bool(chat.is_pinned),
        is_archived=bool(chat.is_archived),
        created_at=chat.created_at,
        updated_at=chat.updated_at,
        messages=messages,
    )


def _build_first_title(messages: List[ChatMessageOut]) -> str:
    for m in messages:
        if m.role == "user" and (m.content or "").strip():
            t = m.content.strip().split("\n")[0][:60]
            return t or "Yeni Sohbet"
    return "Yeni Sohbet"


def _build_summary(messages: List[ChatMessageOut]) -> str:
    last_a = ""
    for m in reversed(messages):
        if m.role == "assistant" and (m.content or "").strip():
            last_a = m.content.strip().split("\n")[0][:120]
            break
    last_u = ""
    for m in reversed(messages):
        if m.role == "user" and (m.content or "").strip():
            last_u = m.content.strip().split("\n")[0][:80]
            break
    parts = [p for p in [last_u, last_a] if p]
    return " · ".join(parts)


def _replace_messages(session: Session, chat: Chat, new_messages: List[ChatMessageOut]):
    """Belirli bir sohbetin tüm eski mesajlarını silip yenilerini yazar."""
    # Eskileri sil
    old = session.exec(select(ChatMessage).where(ChatMessage.chat_id == chat.id)).all()
    for m in old:
        session.delete(m)
    session.flush()
    # Yenileri ekle
    for idx, m in enumerate(new_messages or []):
        usage_json = "{}"
        try:
            usage_json = json.dumps(m.meta_usage or {}, ensure_ascii=False)
        except Exception:
            usage_json = "{}"
        db_msg = ChatMessage(
            chat_id=chat.id,
            role=m.role or "user",
            content=m.content or "",
            warnings=m.warnings or "",
            meta_model=m.meta_model or "",
            meta_router=m.meta_router or "",
            meta_from_cache=bool(m.meta_from_cache),
            meta_usage_json=usage_json,
            is_error=bool(m.is_error),
            order_index=m.order_index if m.order_index else idx,
            created_at=m.created_at or datetime.now().isoformat(),
        )
        session.add(db_msg)
    chat.messages_count = len(new_messages or [])
    chat.updated_at = datetime.now().isoformat()
    session.add(chat)


# ── Chat Endpoints ────────────────────────────────────────────────────

@api_router.get("/chats", response_model=List[ChatListItem])
async def list_chats(
    session_uuid: Optional[str] = Query(default=None),
    include_archived: bool = Query(default=False),
    session: Session = Depends(get_session),
):
    """Oturuma ait sohbetleri listeler (en son güncellenen en üstte)."""
    owner = _require_session_uuid(session_uuid)
    stmt = select(Chat).where(Chat.session_uuid == owner)
    if not include_archived:
        stmt = stmt.where(Chat.is_archived == False)
    # Önce pinned olanlar, sonra updated_at azalan
    stmt = stmt.order_by(Chat.is_pinned.desc(), Chat.updated_at.desc())
    rows = session.exec(stmt).all()
    return [_chat_to_listitem(r) for r in rows]


@api_router.get("/chats/{chat_id}", response_model=ChatOut)
async def get_chat(
    chat_id: int,
    session_uuid: Optional[str] = Query(default=None),
    session: Session = Depends(get_session),
):
    """Tek bir sohbeti (mesajlarıyla birlikte) döner."""
    chat = session.get(Chat, chat_id)
    if not chat:
        raise HTTPException(status_code=404, detail="Sohbet bulunamadı")
    owner = _require_session_uuid(session_uuid)
    if chat.session_uuid != owner:
        raise HTTPException(status_code=404, detail="Sohbet bulunamadı")
    return _chat_to_out(chat, session, include_messages=True)


@api_router.post("/chats", response_model=ChatOut, status_code=201)
async def create_chat(req: ChatCreate, session: Session = Depends(get_session)):
    """Yeni bir sohbet oluşturur (isteğe bağlı ilk mesajlarla birlikte)."""
    owner = _require_session_uuid(req.session_uuid)
    title = req.title or _build_first_title(req.messages)
    chat = Chat(
        title=title,
        summary=_build_summary(req.messages),
        user_id=None,
        session_uuid=owner,
        selected_model=req.selected_model or "",
        router_logic=req.router_logic or "balanced",
        messages_count=len(req.messages or []),
        is_pinned=False,
        is_archived=False,
    )
    session.add(chat)
    session.commit()
    session.refresh(chat)
    if req.messages:
        _replace_messages(session, chat, req.messages)
        chat.summary = _build_summary(req.messages)
        chat.title = req.title or _build_first_title(req.messages)
        session.add(chat)
        session.commit()
        session.refresh(chat)
    return _chat_to_out(chat, session, include_messages=True)


@api_router.put("/chats/{chat_id}", response_model=ChatOut)
async def update_chat(
    chat_id: int,
    req: ChatUpdate,
    session_uuid: Optional[str] = Query(default=None),
    session: Session = Depends(get_session),
):
    """Sohbet başlığı, ayarları VE/VEYA mesajları günceller."""
    chat = session.get(Chat, chat_id)
    if not chat:
        raise HTTPException(status_code=404, detail="Sohbet bulunamadı")
    owner = _require_session_uuid(session_uuid)
    if chat.session_uuid != owner:
        raise HTTPException(status_code=404, detail="Sohbet bulunamadı")

    if req.title is not None:
        chat.title = req.title
    if req.selected_model is not None:
        chat.selected_model = req.selected_model
    if req.router_logic is not None:
        chat.router_logic = req.router_logic
    if req.is_pinned is not None:
        chat.is_pinned = req.is_pinned
    if req.is_archived is not None:
        chat.is_archived = req.is_archived
    chat.updated_at = datetime.now().isoformat()

    if req.messages is not None:
        _replace_messages(session, chat, req.messages)
        chat.summary = _build_summary(req.messages)
        if not req.title and req.messages:
            chat.title = _build_first_title(req.messages)
        session.add(chat)

    session.commit()
    session.refresh(chat)
    return _chat_to_out(chat, session, include_messages=True)


@api_router.delete("/chats/{chat_id}", status_code=204)
async def delete_chat(
    chat_id: int,
    session_uuid: Optional[str] = Query(default=None),
    session: Session = Depends(get_session),
):
    """Sohbeti ve bağlı tüm mesajları siler."""
    chat = session.get(Chat, chat_id)
    if not chat:
        raise HTTPException(status_code=404, detail="Sohbet bulunamadı")
    owner = _require_session_uuid(session_uuid)
    if chat.session_uuid != owner:
        raise HTTPException(status_code=404, detail="Sohbet bulunamadı")
    # Mesajları sil
    msgs = session.exec(select(ChatMessage).where(ChatMessage.chat_id == chat.id)).all()
    for m in msgs:
        session.delete(m)
    session.delete(chat)
    session.commit()
    return None
