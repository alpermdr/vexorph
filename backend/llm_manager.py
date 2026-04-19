import litellm
import asyncio
import time
from typing import List, Dict, Any, Optional
from config import (
    LLM_TIMEOUT, MAX_RETRIES, RETRY_DELAY,
    CACHE_ENABLED, RESPONSE_CACHE_TTL,
    get_available_models
)
from cache_manager import cache_manager
from cost_tracker import cost_tracker
from performance_tracker import performance_tracker
from logging_config import logger
from dotenv import load_dotenv

load_dotenv()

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
    Prefer cheaper/faster models as fallbacks.
    """
    all_models = get_available_models()
    # Sort by priority (lower = better), then cost
    sorted_models = sorted(
        all_models,
        key=lambda m: (m.priority, m.cost_per_1m_input + m.cost_per_1m_output)
    )
    
    chain = [primary_model_id]
    for m in sorted_models:
        if m.id != primary_model_id and m.id not in chain:
            chain.append(m.id)
    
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
    
    for attempt in range(MAX_RETRIES):
        try:
            logger.debug(f"LLM attempt {attempt + 1}/{MAX_RETRIES}: {model_id}")
            response = await asyncio.wait_for(
                litellm.acompletion(
                    model=model_id,
                    messages=messages,
                    timeout=LLM_TIMEOUT
                ),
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
                await asyncio.sleep(RETRY_DELAY * (2 ** attempt))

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
                await asyncio.sleep(RETRY_DELAY * (2 ** attempt))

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

            return {
                "model_used": response.get("model", current_model),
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
    return {
        "error": f"ALL MODELS FAILED:\n{all_failures}",
        "model_tried": "all-fallbacks",
        "from_cache": False,
    }
