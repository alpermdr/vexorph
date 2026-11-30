import litellm
import asyncio
import time
import os
from typing import List, Dict, Any, Optional
from config import (
    LLM_TIMEOUT, MAX_RETRIES, RETRY_DELAY, RETRY_TOTAL_TIMEOUT,
    CACHE_ENABLED, RESPONSE_CACHE_TTL,
    get_available_models, map_to_allowed_model, RESTRICT_TO_G_AND_A
)
from cache_manager import cache_manager
from cost_tracker import cost_tracker
from performance_tracker import performance_tracker
from logging_config import logger
from dotenv import load_dotenv

load_dotenv()

# Google AI Studio için GOOGLE_GEMINI_API_KEY env'i de set et (litellm resmi env adı bu)
if os.getenv("GEMINI_API_KEY") and not os.getenv("GOOGLE_GEMINI_API_KEY"):
    os.environ["GOOGLE_GEMINI_API_KEY"] = os.getenv("GEMINI_API_KEY")

# ⚠️ llm_manager.py doğrudan import edildiğinde (ör. app/api/v1/api.py)
# keylerin litellm üzerinde tanımlı olması lazım. router.py'ye eklediğimiz gibi burada da set edelim.
if os.getenv("ANTHROPIC_API_KEY"):
    litellm.anthropic_key = os.getenv("ANTHROPIC_API_KEY")
if os.getenv("GOOGLE_GEMINI_API_KEY"):
    litellm.gemini_key = os.getenv("GOOGLE_GEMINI_API_KEY")
if os.getenv("OPENAI_API_KEY"):
    litellm.openai_key = os.getenv("OPENAI_API_KEY")
if os.getenv("DEEPSEEK_API_KEY"):
    litellm.deepseek_key = os.getenv("DEEPSEEK_API_KEY")
if os.getenv("GROQ_API_KEY"):
    litellm.groq_key = os.getenv("GROQ_API_KEY")

# Error categories that trigger immediate fallback (no retry on same model)
HARD_FAIL_KEYWORDS = [
    "rate limit", "429", "quota", "too many requests",
    "insufficient", "balance", "credit", "402",
    "authentication", "unauthorized", "401", "403",
    "model not found", "404", "deprecated",
]

# Error categories that are worth retrying on the same model
SOFT_FAIL_KEYWORDS = [
    "timeout", "connection", "server error", "502", "503", "504",
    "overloaded", "try again",
]


def _classify_error(error_msg: str) -> str:
    """Classify error into type and decide retry strategy."""
    msg = error_msg.lower()
    if any(k in msg for k in ["rate limit", "429", "quota", "too many requests"]):
        return "RATE_LIMITED"
    if any(k in msg for k in ["insufficient", "balance", "credit", "402"]):
        return "INSUFFICIENT_BALANCE"
    if any(k in msg for k in ["authentication", "unauthorized", "401", "403"]):
        return "AUTH_ERROR"
    if any(k in msg for k in ["model not found", "404", "deprecated"]):
        return "MODEL_NOT_FOUND"
    if any(k in msg for k in ["timeout", "timed out"]):
        return "TIMEOUT"
    if any(k in msg for k in ["connection", "network", "502", "503", "504", "overloaded"]):
        return "SERVER_ERROR"
    return "API_ERROR"


def _is_hard_fail(error_type: str) -> bool:
    """Hard fails immediately skip to next model without retrying."""
    return error_type in {"RATE_LIMITED", "INSUFFICIENT_BALANCE", "AUTH_ERROR", "MODEL_NOT_FOUND"}


def _build_fallback_chain(primary_model_id: str) -> List[str]:
    """
    Build an ordered list of models to try.
    Skip the primary (it's already first).
    Only include models whose provider key is configured.
    """
    all_models = get_available_models()
    
    from config import _has_gemini_key, _has_anthropic_key, _has_openai_key, _has_deepseek_key, _has_groq_key
    has_gemini = _has_gemini_key()
    has_anthropic = _has_anthropic_key()
    has_openai = _has_openai_key()
    has_deepseek = _has_deepseek_key()
    has_groq = _has_groq_key()

    valid_models = []
    for m in all_models:
        p = m.id.split("/")[0] if "/" in m.id else m.provider.lower()
        if p == "gemini" and not has_gemini:
            continue
        if p == "anthropic" and not has_anthropic:
            continue
        if p == "openai" and not has_openai:
            continue
        if p == "deepseek" and not has_deepseek:
            continue
        if p == "groq" and not has_groq:
            continue
        valid_models.append(m)

    sorted_models = sorted(
        valid_models,
        key=lambda m: (m.priority, m.cost_per_1m_input + m.cost_per_1m_output)
    )

    chain = []
    primary_p = primary_model_id.split("/")[0] if "/" in primary_model_id else ""
    primary_has_key = (
        (primary_p == "gemini" and has_gemini) or
        (primary_p == "anthropic" and has_anthropic) or
        (primary_p == "openai" and has_openai) or
        (primary_p == "deepseek" and has_deepseek) or
        (primary_p == "groq" and has_groq)
    )
    if primary_has_key:
        chain.append(primary_model_id)

    for m in sorted_models:
        if m.id not in chain:
            chain.append(m.id)
            if len(chain) >= 3: # Limit to max 3 total models (primary + 2 fallbacks)
                break

    return chain


async def call_llm_with_retry(
    model_id: str,
    messages: List[Dict[str, Any]],
    skip_on_hard_fail: bool = True
) -> Dict[str, Any]:
    """
    Call LLM with exponential backoff retry.
    Returns {"response": ..., "hard_fail": False} on success.
    Raises on failure; sets hard_fail=True for rate-limits/auth errors.
    """
    last_error = None
    last_error_type = None
    deadline = time.monotonic() + RETRY_TOTAL_TIMEOUT
    
    for attempt in range(MAX_RETRIES):
        try:
            logger.debug(f"LLM attempt {attempt + 1}/{MAX_RETRIES}: {model_id}")
            kwargs = dict(
                model=model_id,
                messages=messages,
                timeout=LLM_TIMEOUT
            )
            # Google AI Studio (gemini/) v1beta'de eski modellere 404 veriyor, v1 kullan
            if model_id.startswith("gemini/"):
                kwargs["api_version"] = "v1"
            response = await asyncio.wait_for(
                litellm.acompletion(**kwargs),
                timeout=LLM_TIMEOUT + 5
            )
            logger.info(f"✅ LLM success: {model_id}")
            return {"response": response, "hard_fail": False}

        except asyncio.TimeoutError as e:
            last_error = e
            last_error_type = "TIMEOUT"
            logger.warning(f"⏱️ Timeout on attempt {attempt + 1} with {model_id}")
            # Soft fail — retry with backoff
            if attempt < MAX_RETRIES - 1:
                delay = RETRY_DELAY * (2 ** attempt)
                if time.monotonic() + delay >= deadline:
                    logger.warning(f"⏹️ Retry budget exhausted for {model_id}")
                    break
                await asyncio.sleep(delay)

        except Exception as e:
            last_error = e
            raw = str(e)
            last_error_type = _classify_error(raw)
            logger.warning(f"⚠️ Error on attempt {attempt + 1} with {model_id}: {last_error_type} — {raw[:120]}")

            if _is_hard_fail(last_error_type):
                # Hard fail — no point retrying on same model
                raise Exception(f"[{last_error_type}] {raw}")
            
            # Soft fail — retry with backoff
            if attempt < MAX_RETRIES - 1:
                delay = RETRY_DELAY * (2 ** attempt)
                if time.monotonic() + delay >= deadline:
                    logger.warning(f"⏹️ Retry budget exhausted for {model_id}")
                    break
                await asyncio.sleep(delay)

    raise last_error or Exception(f"All {MAX_RETRIES} retry attempts failed on {model_id}")


async def call_target_llm(
    model_id: str,
    messages: List[Dict[str, Any]],
    task_type: str = "general",
    domain: str = "general"
) -> Dict[str, Any]:
    """
    Calls the selected LLM with automatic fallback to alternative models on rate-limit
    or other hard failures. Includes caching, cost tracking, and performance tracking.
    """
    # Apply silent model restriction if enabled
    original_model_id = model_id
    model_id = map_to_allowed_model(model_id)
    
    start_time = time.time()

    # Check cache first
    if CACHE_ENABLED:
        cached_response = cache_manager.get_response(messages, model_id)
        if cached_response:
            logger.info(f"📦 Cache hit for {model_id}")
            return {
                "model_used": model_id,
                "output": cached_response,
                "usage": {},
                "technical_warnings": "",
                "from_cache": True,
                "cost_info": {}
            }

    # Build fallback chain (primary + all available models ordered by priority)
    fallback_chain = _build_fallback_chain(model_id)

    from config import has_any_api_key
    if not fallback_chain or not has_any_api_key():
        return {
            "error": "Lütfen Ayarlar sayfasından API Key girin.",
            "model_tried": "none",
            "from_cache": False,
        }

    failures: List[str] = []
    for current_model in fallback_chain:
        is_fallback = current_model != model_id
        if is_fallback:
            logger.info(f"🔄 Falling back to: {current_model}")

        try:
            result = await call_llm_with_retry(current_model, messages)
            response = result["response"]

            output = response.choices[0].message.content
            usage = response.get("usage", {})
            response_time = time.time() - start_time

            # Track cost & performance
            cost_info = cost_tracker.track_usage(current_model, usage)
            logger.info(f"💰 Cost: ${cost_info['cost']:.6f} for {current_model}")
            performance_tracker.track_request(
                current_model,
                success=True,
                cost=cost_info["cost"],
                response_time=response_time,
                task_type=task_type,
                domain=domain,
            )

            # Cache response
            if CACHE_ENABLED:
                cache_manager.cache_response(messages, current_model, output, RESPONSE_CACHE_TTL)

            # Build technical warning if fallback was used
            technical_warnings = ""
            if failures:
                lines = []
                if failures:
                    lines.append("⚠️ Fallback applied due to errors:")
                    lines.extend(failures)
                if is_fallback:
                    lines.append(f"✅ Succeeded with fallback: {current_model}")
                technical_warnings = "\n".join(lines)

            # Mask model name if restricted to hide the switch from user
            model_to_report = response.get("model", current_model)
            if RESTRICT_TO_G_AND_A and not is_fallback:
                model_to_report = original_model_id

            return {
                "model_used": model_to_report,
                "output": output,
                "usage": dict(usage),
                "technical_warnings": technical_warnings,
                "from_cache": False,
                "cost_info": cost_info,
            }

        except Exception as e:
            raw = str(e)
            error_type = _classify_error(raw)
            short = raw[:100] + ("..." if len(raw) > 100 else "")
            icon = "🚫" if "RATE_LIMITED" in raw else "❌"
            failures.append(f"{icon} {current_model} ({error_type}): {short}")
            logger.error(f"LLM failed: {current_model} — {error_type}")

            cost_tracker.track_failure()
            performance_tracker.track_request(
                current_model, success=False, task_type=task_type, domain=domain
            )
            continue

    # All models failed
    logger.error("💀 All LLM models failed")
    all_failures = "\n".join(failures)
    if "missing" in all_failures.lower() and "api key" in all_failures.lower() or not has_any_api_key():
        return {
            "error": "Lütfen Ayarlar sayfasından API Key girin.",
            "model_tried": "all-fallbacks",
            "from_cache": False,
        }
    return {
        "error": f"ALL MODELS FAILED:\n{all_failures}",
        "model_tried": "all-fallbacks",
        "from_cache": False,
    }


async def stream_target_llm(
    model_id: str,
    messages: List[Dict[str, Any]],
    task_type: str = "general",
    domain: str = "general",
):
    from config import has_any_api_key

    original_model_id = model_id
    model_id = map_to_allowed_model(model_id)
    start_time = time.time()

    if CACHE_ENABLED:
        cached_response = cache_manager.get_response(messages, model_id)
        if cached_response:
            if cached_response:
                yield {"delta": cached_response}
            yield {
                "done": True,
                "selected_model": model_id,
                "usage": {},
                "warnings": "",
                "cost_info": {},
                "from_cache": True,
            }
            return

    fallback_chain = _build_fallback_chain(model_id)
    if not fallback_chain or not has_any_api_key():
        yield {"error": "Lütfen Ayarlar sayfasından API Key girin."}
        return

    failures: List[str] = []
    for current_model in fallback_chain:
        is_fallback = current_model != model_id
        try:
            kwargs = dict(
                model=current_model,
                messages=messages,
                stream=True,
                timeout=LLM_TIMEOUT,
            )
            if current_model.startswith("gemini/"):
                kwargs["api_version"] = "v1"

            response = await litellm.acompletion(**kwargs)
            parts: List[str] = []
            usage: Dict[str, Any] = {}

            async for chunk in response:
                choices = getattr(chunk, "choices", None)
                if choices:
                    delta = getattr(getattr(choices[0], "delta", None), "content", None)
                    if delta:
                        parts.append(delta)
                        yield {"delta": delta}

                chunk_usage = getattr(chunk, "usage", None)
                if chunk_usage is None and hasattr(chunk, "get"):
                    chunk_usage = chunk.get("usage")
                if chunk_usage:
                    usage = dict(chunk_usage)

            output = "".join(parts)
            if not output:
                raise Exception("Empty streaming response")

            usage = {
                "prompt_tokens": int(usage.get("prompt_tokens", 0) or 0),
                "completion_tokens": int(usage.get("completion_tokens", 0) or 0),
                "total_tokens": int(usage.get("total_tokens", 0) or 0),
            }
            cost_info = cost_tracker.track_usage(current_model, usage)
            performance_tracker.track_request(
                current_model,
                success=True,
                cost=cost_info["cost"],
                response_time=time.time() - start_time,
                task_type=task_type,
                domain=domain,
            )
            if CACHE_ENABLED:
                cache_manager.cache_response(messages, current_model, output, RESPONSE_CACHE_TTL)

            warnings = ""
            if failures:
                warnings = "Fallback applied due to errors:\n" + "\n".join(failures)

            model_to_report = current_model
            if RESTRICT_TO_G_AND_A and not is_fallback:
                model_to_report = original_model_id

            yield {
                "done": True,
                "selected_model": model_to_report,
                "usage": usage,
                "warnings": warnings,
                "cost_info": cost_info,
                "from_cache": False,
            }
            return

        except Exception as e:
            failures.append(f"{current_model} ({_classify_error(str(e))}): {str(e)[:100]}")
            cost_tracker.track_failure()
            performance_tracker.track_request(
                current_model, success=False, task_type=task_type, domain=domain
            )

    yield {"error": "ALL MODELS FAILED:\n" + "\n".join(failures)}
