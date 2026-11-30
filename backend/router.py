import litellm
import json
import asyncio
import time
import os
from typing import List, Dict, Any, Optional
from config import ROUTER_MODEL, ROUTER_TIMEOUT, CACHE_ENABLED, ROUTER_CACHE_TTL, AVAILABLE_MODELS
from prompt_analyzer import prompt_analyzer
from cache_manager import cache_manager
from cost_tracker import cost_tracker
from performance_tracker import performance_tracker
from logging_config import logger
from llm_manager import _classify_error, _is_hard_fail
from dotenv import load_dotenv

load_dotenv()

# Google AI Studio için GOOGLE_GEMINI_API_KEY env'i de set et (litellm resmi env adı bu)
if os.getenv("GEMINI_API_KEY") and not os.getenv("GOOGLE_GEMINI_API_KEY"):
    os.environ["GOOGLE_GEMINI_API_KEY"] = os.getenv("GEMINI_API_KEY")

# Pass API keys explicitly to litellm so both providers work side-by-side
# ⚠️ ÖNEMLİ: Google AI Studio için vertex_key DEĞİL, gemini_key kullan!
# (vertex_key Google Cloud Vertex AI içindir, AI Studio değil)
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

ROUTER_SYSTEM_PROMPT = """
You are the Vexorph Pilot. Your job is to:
1. Analyze the user's query and the provided technical analysis.
2. Optimize the user's query for the target LLM to ensure the best possible response. 
   - Focus strictly on clarity, context, and instruction quality.
   - ⚠️ CRITICAL RULES: 
     - NO meta-talk in "optimized_query".
     - NO greetings like "Good luck Claude!" or "Optimizing this for you...".
     - NO self-congratulatory or self-praise comments.
     - The "optimized_query" must contain ONLY the cleaned and improved intent to be processed.
3. Select the most appropriate model based on complexity, task type, and cost sensitivity. 
   - Cost sensitivity (0=cheaper, 100=premium focus).

Available Models:
{models_list}

Response Format (MUST BE VALID JSON):
{{
    "thinking": "Your internal logic (hidden from user).",
    "selected_model_id": "EXACT ID from the list",
    "optimized_query": "The improved prompt ONLY. No intro, no meta-talk, no conversational filler.",
    "reasoning": "A 1-sentence summary for the user explaining the choice."
}}
"""

# Fallback router models — only direct providers, ordered by cheapness/speed
# (Sadece Google AI Studio ve Anthropic tarafından 2025'te KALDIRILMAYAN modeller)
ROUTER_FALLBACK_MODELS = [
    "gemini/gemini-3.5-flash-lite",
    "gemini/gemini-3.5-flash",
    "gemini/gemini-3.6-flash",
    "anthropic/claude-haiku-4-5-20251001",
]


def _build_router_chain(primary_router_id: str) -> List[str]:
    """Build ordered list of active router models to try."""
    from config import _has_gemini_key, _has_anthropic_key, _has_openai_key, _has_deepseek_key, _has_groq_key
    has_gemini = _has_gemini_key()
    has_anthropic = _has_anthropic_key()

    candidates = [primary_router_id] + ROUTER_FALLBACK_MODELS
    chain = []
    for m in candidates:
        if m in chain:
            continue
        p = m.split("/")[0] if "/" in m else ""
        if p == "gemini" and not has_gemini:
            continue
        if p == "anthropic" and not has_anthropic:
            continue
        chain.append(m)
        if len(chain) >= 2: # Keep router chain extremely fast (max 2 attempts)
            break

    return chain


async def _call_router_model(
    router_id: str,
    messages: List[Dict],
    timeout: int
) -> Dict[str, Any]:
    """
    Attempt a single router LLM call. Returns parsed JSON result dict.
    Raises exception on failure.
    """
    kwargs = dict(
        model=router_id,
        messages=messages,
        response_format={"type": "json_object"},
        timeout=timeout
    )
    # Google AI Studio (gemini/) v1beta'de eski modellere 404 veriyor, v1 kullan
    if router_id.startswith("gemini/"):
        kwargs["api_version"] = "v1"

    response = await asyncio.wait_for(
        litellm.acompletion(**kwargs),
        timeout=timeout + 5
    )
    raw_content = response.choices[0].message.content
    usage = response.get("usage", {})
    result = json.loads(raw_content)
    return result, usage, response


async def route_query(
    query: str,
    history: List[Dict] = None,
    cost_sensitivity: int = 50,
    router_model: Optional[str] = None
) -> Dict[str, Any]:
    """
    Routes the query to the optimal LLM based on analysis and router LLM decision.
    If the primary router LLM hits a rate limit or other hard error, it automatically
    tries fallback router models before degrading to local heuristics.
    """
    primary_router_id = router_model or ROUTER_MODEL

    # 1. Check Cache
    if CACHE_ENABLED:
        cached = cache_manager.get_router_decision(query, primary_router_id, cost_sensitivity)
        if cached:
            logger.info(f"Router decision from cache for: {query[:50]}...")
            result = dict(cached)
            result["from_cache"] = True
            return result

    # 2. Local Heuristic Analysis (always done — used as fallback if all routers fail)
    analysis = prompt_analyzer.analyze(query, history, cost_sensitivity)
    rec = analysis["recommendation"]

    # 3. Prepare router prompt
    models_info = "\n".join(
        [f"- {m.id}: {m.name} ({m.category}) - {m.description}" for m in AVAILABLE_MODELS]
    )
    prompt = f"""
    User Query: {query}
    Cost Sensitivity: {cost_sensitivity}/100
    
    Local Heuristic Analysis:
    - Task Type: {analysis['task_type']}
    - Domain: {analysis['domain']}
    - Complexity Score: {analysis['complexity']}/10
    - Has Code: {analysis['has_code']}
    - Suggested Tier: {rec['tier']} (based on primary model: {rec['primary_model']})
    
    Please provide the optimized query and confirm the best model.
    """
    router_messages = [
        {"role": "system", "content": ROUTER_SYSTEM_PROMPT.format(models_list=models_info)},
        {"role": "user", "content": prompt}
    ]

    # 4. Try router models in order (primary → fallbacks)
    router_chain = _build_router_chain(primary_router_id)
    router_failures: List[str] = []

    for router_id in router_chain:
        is_fallback = router_id != primary_router_id
        if is_fallback:
            logger.info(f"🔄 Trying fallback pilot: {router_id}")
        else:
            logger.info(f"Calling Vexorph Pilot ({router_id})...")

        try:
            start_time = asyncio.get_event_loop().time()
            result, usage, response = await _call_router_model(router_id, router_messages, ROUTER_TIMEOUT)
            response_time = asyncio.get_event_loop().time() - start_time

            # Track cost and performance
            cost_info = cost_tracker.track_usage(router_id, usage)
            performance_tracker.track_request(
                router_id,
                success=True,
                cost=cost_info["cost"],
                response_time=response_time,
                task_type="routing",
                domain="meta"
            )
            logger.info(f"💰 Pilot Cost: ${cost_info['cost']:.6f} for {router_id}")

            result["analysis"] = analysis
            result["router_used"] = router_id
            result["from_cache"] = False
            result["router_cost_info"] = cost_info

            # Attach warning if we fell back
            if router_failures:
                warning_lines = ["⚠️ Router fallback applied:"] + router_failures
                if is_fallback:
                    warning_lines.append(f"✅ Succeeded with fallback router: {router_id}")
                result["technical_warnings"] = "\n".join(warning_lines)
            else:
                result["technical_warnings"] = ""

            if CACHE_ENABLED:
                cache_manager.cache_router_decision(
                    query, result, router_id, cost_sensitivity, ROUTER_CACHE_TTL
                )

            return result

        except Exception as e:
            raw = str(e)
            error_type = _classify_error(raw)
            short = raw[:100] + ("..." if len(raw) > 100 else "")

            icon = "🚫" if error_type == "RATE_LIMITED" else "❌"

            router_failures.append(f"{icon} {router_id} ({error_type}): {short}")
            logger.warning(f"Router {router_id} failed: {error_type} — {short}")

            cost_tracker.track_failure()
            performance_tracker.track_request(router_id, success=False, task_type="routing", domain="meta")
            continue

    # 5. All router models failed — degrade to local heuristics
    logger.error("💀 All router LLMs failed — using local heuristic fallback")
    warning = "⚠️ All router LLMs failed:\n" + "\n".join(router_failures)

    return {
        "thinking": f"All router LLMs failed. Using local heuristic analysis.\n{warning}",
        "selected_model_id": rec["primary_model"],
        "optimized_query": query,
        "reasoning": f"Chosen by local heuristics (tier: {rec['tier']}) after all routers failed.",
        "analysis": analysis,
        "router_used": "local-heuristic",
        "technical_warnings": warning,
        "from_cache": False,
        "router_cost_info": {}
    }
