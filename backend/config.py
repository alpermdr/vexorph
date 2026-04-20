import os
import json
from pydantic import BaseModel
from typing import List, Dict, Optional

class ModelInfo(BaseModel):
    id: str
    name: str
    provider: str = "custom"
    description: str = ""
    category: str = "general"  # logic, creative, fast, value, coding
    cost_per_1m_input: float = 0.0  # Cost per 1M input tokens
    cost_per_1m_output: float = 0.0  # Cost per 1M output tokens
    priority: int = 5  # 1-10, lower = higher priority for fallback

DEFAULT_MODELS: List[ModelInfo] = [
    # ── Google AI Studio (Direct) ──────────────────────────────────────────
    ModelInfo(id="gemini/gemini-2.5-pro",        name="Gemini 2.5 Pro",        provider="Google",    category="logic",
              description="Most powerful multimodal model for complex logic and reasoning.",
              cost_per_1m_input=1.25,  cost_per_1m_output=5.00,  priority=3),
    ModelInfo(id="gemini/gemini-2.5-flash",       name="Gemini 2.5 Flash",      provider="Google",    category="fast",
              description="Extremely fast and capable mid-size model.",
              cost_per_1m_input=0.075, cost_per_1m_output=0.30,  priority=1),
    ModelInfo(id="gemini/gemini-2.5-flash-lite",  name="Gemini 2.5 Flash-Lite", provider="Google",    category="fast",
              description="Highly optimized for extreme speed and low cost.",
              cost_per_1m_input=0.03,  cost_per_1m_output=0.10,  priority=1),
    ModelInfo(id="gemini/gemini-2.0-flash",       name="Gemini 2.0 Flash",      provider="Google",    category="fast",
              description="Fast next-gen model from AI Studio.",
              cost_per_1m_input=0.10,  cost_per_1m_output=0.40,  priority=1),
    ModelInfo(id="gemini/gemini-1.5-pro",         name="Gemini 1.5 Pro",        provider="Google",    category="logic",
              description="Stable version for production workflows.",
              cost_per_1m_input=1.25,  cost_per_1m_output=5.00,  priority=3),
    ModelInfo(id="gemini/gemini-1.5-flash",       name="Gemini 1.5 Flash",      provider="Google",    category="fast",
              description="Legacy stable fast model.",
              cost_per_1m_input=0.075, cost_per_1m_output=0.30,  priority=1),

    # ── Anthropic (Direct) ────────────────────────────────────────────────
    ModelInfo(id="anthropic/claude-4.6",          name="Claude 4.6",            provider="Anthropic", category="logic",
              description="Anthropic's newest and most capable reasoning model.",
              cost_per_1m_input=5.0,   cost_per_1m_output=20.0,  priority=3),
    ModelInfo(id="anthropic/claude-sonnet-4-5",   name="Claude Sonnet 4.5",     provider="Anthropic", category="logic",
              description="Anthropic's latest hybrid reasoning and coding model.",
              cost_per_1m_input=3.0,   cost_per_1m_output=15.0,  priority=4),
    ModelInfo(id="anthropic/claude-3-7-sonnet-20250219", name="Claude 3.7 Sonnet", provider="Anthropic", category="logic",
              description="Advanced reasoning and extended thinking model.",
              cost_per_1m_input=3.0,   cost_per_1m_output=15.0,  priority=4),
    ModelInfo(id="anthropic/claude-3-5-sonnet-20241022", name="Claude 3.5 Sonnet", provider="Anthropic", category="logic",
              description="Best for complex coding and reasoning.",
              cost_per_1m_input=3.0,   cost_per_1m_output=15.0,  priority=5),
    ModelInfo(id="anthropic/claude-3-5-haiku-20241022",  name="Claude 3.5 Haiku",  provider="Anthropic", category="fast",
              description="Extremely fast, intelligent model for quick tasks.",
              cost_per_1m_input=0.80,  cost_per_1m_output=4.00,  priority=1),
    ModelInfo(id="anthropic/claude-3-opus-20240229",     name="Claude 3 Opus",     provider="Anthropic", category="logic",
              description="Most powerful Claude model for highly complex tasks.",
              cost_per_1m_input=15.0,  cost_per_1m_output=75.0,  priority=6),

    # ── OpenAI (Direct) ───────────────────────────────────────────────────
    ModelInfo(id="openai/gpt-4o",       name="GPT-4o",      provider="OpenAI",   category="logic",
              description="OpenAI's flagship multimodal model for complex reasoning.",
              cost_per_1m_input=2.50,  cost_per_1m_output=10.0,  priority=4),
    ModelInfo(id="openai/gpt-4o-mini",  name="GPT-4o Mini", provider="OpenAI",   category="fast",
              description="Small, fast, and affordable model for lightweight tasks.",
              cost_per_1m_input=0.15,  cost_per_1m_output=0.60,  priority=1),

    # ── DeepSeek (Tier 3 Fallback) ────────────────────────────────────────
    ModelInfo(id="deepseek/deepseek-reasoner", name="DeepSeek-R1",   provider="DeepSeek", category="logic",
              description="Deep reasoning model — Tier 3 fallback for outages.",
              cost_per_1m_input=0.55,  cost_per_1m_output=2.19,  priority=7),
    ModelInfo(id="deepseek/deepseek-chat",     name="DeepSeek-V3",   provider="DeepSeek", category="fast",
              description="Fast and cost-effective chat model — emergency fallback.",
              cost_per_1m_input=0.27,  cost_per_1m_output=1.10,  priority=7),

    # ── Meta Llama (via Groq) ───────────────────────────────────────────
    ModelInfo(id="groq/llama-3.3-70b-versatile", name="Llama 3.3 70B", provider="Meta (Groq)", category="fast",
              description="Extremely fast open-weights model, excellent for parsing and routing.",
              cost_per_1m_input=0.59,  cost_per_1m_output=0.79,  priority=2),
    ModelInfo(id="groq/llama-3.1-405b-reasoning", name="Llama 3.1 405B", provider="Meta (Groq)", category="logic",
              description="Flagship open-weights model for complex reasoning and large context.",
              cost_per_1m_input=0.79,  cost_per_1m_output=2.99,  priority=4),

    # ── Anthropic Next-Gen ────────────────────────────────────────────────
    ModelInfo(id="anthropic/claude-4.7-opus",     name="Claude 4.7 Opus", provider="Anthropic", category="logic",
              description="The pinnacle of AI reasoning and complex task execution.",
              cost_per_1m_input=15.0,  cost_per_1m_output=75.0,  priority=3),
]

def _merge_models(defaults: List[ModelInfo], overrides: List[ModelInfo]) -> List[ModelInfo]:
    merged = list(defaults)
    index = {model.id: i for i, model in enumerate(merged)}
    for model in overrides:
        if model.id in index:
            merged[index[model.id]] = model
        else:
            merged.append(model)
    return merged

def _load_model_overrides() -> List[ModelInfo]:
    raw = os.getenv("MODEL_OVERRIDES_JSON", "").strip()
    if not raw:
        return []
    try:
        data = json.loads(raw)
    except Exception:
        return []
    if not isinstance(data, list):
        return []
    models = []
    for item in data:
        if isinstance(item, dict) and item.get("id"):
            models.append(ModelInfo(**item))
    return models

MODEL_OVERRIDES: List[ModelInfo] = _load_model_overrides()
AVAILABLE_MODELS: List[ModelInfo] = _merge_models(DEFAULT_MODELS, MODEL_OVERRIDES)

def get_available_models() -> List[ModelInfo]:
    return list(AVAILABLE_MODELS)

def get_default_model_ids() -> set:
    return {model.id for model in DEFAULT_MODELS}

def get_override_model_ids() -> set:
    return {model.id for model in MODEL_OVERRIDES}

def upsert_model(model: ModelInfo) -> None:
    for i, existing in enumerate(MODEL_OVERRIDES):
        if existing.id == model.id:
            MODEL_OVERRIDES[i] = model
            break
    else:
        MODEL_OVERRIDES.append(model)
    AVAILABLE_MODELS[:] = _merge_models(DEFAULT_MODELS, MODEL_OVERRIDES)

def remove_model(model_id: str) -> bool:
    removed = False
    for i, existing in enumerate(list(MODEL_OVERRIDES)):
        if existing.id == model_id:
            del MODEL_OVERRIDES[i]
            removed = True
            break
    if removed:
        AVAILABLE_MODELS[:] = _merge_models(DEFAULT_MODELS, MODEL_OVERRIDES)
    return removed

def get_model_overrides_json() -> str:
    return json.dumps([model.model_dump() for model in MODEL_OVERRIDES], ensure_ascii=False)

# Vexorph Pilot Configuration
ROUTER_MODEL = os.getenv("ROUTER_MODEL", "gemini/gemini-2.5-flash")
ROUTER_API_BASE = os.getenv("ROUTER_API_BASE", "")

# Timeout Configuration (seconds)
ROUTER_TIMEOUT = int(os.getenv("ROUTER_TIMEOUT", "30"))
LLM_TIMEOUT = int(os.getenv("LLM_TIMEOUT", "60"))

# Retry Configuration
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
RETRY_DELAY = float(os.getenv("RETRY_DELAY", "1.0"))  # seconds

# Cache Configuration
CACHE_ENABLED = os.getenv("CACHE_ENABLED", "true").lower() == "true"
ROUTER_CACHE_TTL = int(os.getenv("ROUTER_CACHE_TTL", "3600"))  # 1 hour
RESPONSE_CACHE_TTL = int(os.getenv("RESPONSE_CACHE_TTL", "1800"))  # 30 minutes

# Redis + Semantic Cache Configuration
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
REDIS_ENABLED = os.getenv("REDIS_ENABLED", "true").lower() == "true"
SEMANTIC_CACHE_TTL = int(os.getenv("SEMANTIC_CACHE_TTL", "86400"))          # 24 hours
SEMANTIC_CACHE_THRESHOLD = float(os.getenv("SEMANTIC_CACHE_THRESHOLD", "5.0"))   # BM25 score
SEMANTIC_CACHE_MAX_SIZE = int(os.getenv("SEMANTIC_CACHE_MAX_SIZE", "500"))

# Performance Limits
MAX_FALLBACKS = int(os.getenv("MAX_FALLBACKS", "4"))
MPDE_MAX_STEPS = int(os.getenv("MPDE_MAX_STEPS", "8"))
MPDE_PARALLELISM = int(os.getenv("MPDE_PARALLELISM", "3"))

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

def get_fallback_models_by_priority() -> List[str]:
    """Get fallback models sorted by priority (cost-effectiveness)"""
    sorted_models = sorted(AVAILABLE_MODELS, key=lambda m: m.priority)
    return [m.id for m in sorted_models[:4]]  # Top 4 cheapest/best


# ---------------------------------------------------------------------------
# Smart Model Auto-Selector
# ---------------------------------------------------------------------------

def _has_gemini_key() -> bool:
    key = os.getenv("GEMINI_API_KEY", "").strip()
    return bool(key) and key not in ("", "your_gemini_key_here")

def _has_anthropic_key() -> bool:
    key = os.getenv("ANTHROPIC_API_KEY", "").strip()
    return bool(key) and key not in ("", "your_anthropic_key_here")

def _has_openai_key() -> bool:
    key = os.getenv("OPENAI_API_KEY", "").strip()
    return bool(key) and key not in ("", "your_openai_key_here")

def _has_deepseek_key() -> bool:
    key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    return bool(key) and key not in ("", "your_deepseek_key_here")


# Model preference lists per role — ordered best → fallback
# Each entry: (model_id, requires_gemini_key, requires_anthropic_key)
_MODEL_PREFERENCES: Dict[str, List[tuple]] = {
    # Parsing: needs speed + structured JSON output
    "parsing": [
        ("groq/llama-3.3-70b-versatile", True,  False),
        ("gemini/gemini-2.5-flash",      True,  False),
        ("gemini/gemini-2.0-flash",      True,  False),
        ("gemini/gemini-1.5-flash",      True,  False),
        ("anthropic/claude-3-5-haiku-20241022", False, True),
        ("gemini/gemini-1.5-flash",      False, False),  # free quota fallback
    ],
    # Articulator: needs quality output, can be slower
    "presentation": [
        ("anthropic/claude-4.7-opus",    False, True),
        ("anthropic/claude-4.6",         False, True),
        ("anthropic/claude-sonnet-4-5",  False, True),
        ("anthropic/claude-3-7-sonnet-20250219", False, True),
        ("gemini/gemini-2.5-pro",        True,  False),
        ("anthropic/claude-3-5-sonnet-20241022", False, True),
        ("gemini/gemini-2.5-flash",      True,  False),
        ("gemini/gemini-2.0-flash",      True,  False),
        ("gemini/gemini-1.5-pro",        True,  False),
        ("gemini/gemini-1.5-flash",      False, False),  # free quota fallback
    ],
    # Vexorph Pilot: must be cheap and fast
    "routing": [
        ("groq/llama-3.3-70b-versatile", True,  False),
        ("gemini/gemini-2.5-flash",      True,  False),
        ("gemini/gemini-2.0-flash",      True,  False),
        ("gemini/gemini-1.5-flash",      True,  False),
        ("anthropic/claude-3-5-haiku-20241022", False, True),
        ("gemini/gemini-1.5-flash",      False, False),  # free quota fallback
    ],
    # General agent steps
    "agent": [
        ("anthropic/claude-4.7-opus",    False, True),
        ("groq/llama-3.1-405b-reasoning", True, False),
        ("anthropic/claude-4.6",         False, True),
        ("anthropic/claude-sonnet-4-5",  False, True),
        ("anthropic/claude-3-7-sonnet-20250219", False, True),
        ("gemini/gemini-2.5-flash",      True,  False),
        ("anthropic/claude-3-5-sonnet-20241022", False, True),
        ("gemini/gemini-2.5-pro",        True,  False),
        ("gemini/gemini-2.0-flash",      True,  False),
        ("anthropic/claude-3-5-haiku-20241022", False, True),
        ("deepseek/deepseek-reasoner",   False, False),  # Tier 3 fallback
        ("deepseek/deepseek-chat",        False, False),  # Tier 3 fallback
        ("gemini/gemini-1.5-flash",      False, False),  # free quota fallback
    ],
}

# Absolute last-resort free model (no key required beyond Gemini free tier)
_FREE_FALLBACK = "gemini/gemini-1.5-flash"

# ── Orchestrator Configuration ───────────────────────────────────────────
PROFIT_MARGIN_TARGET = float(os.getenv("PROFIT_MARGIN_TARGET", "50.5"))
VEXACLUSTER_TOKEN_MULTIPLIER = float(os.getenv("VEXACLUSTER_TOKEN_MULTIPLIER", "2.0"))
SEMANTIC_MATCH_THRESHOLD = float(os.getenv("SEMANTIC_CACHE_THRESHOLD", "0.86"))


def get_best_model_for_role(role: str = "agent") -> str:
    """
    Automatically select the best available model for the given role
    based on which API keys are currently configured.

    Roles: 'parsing', 'presentation', 'routing', 'agent'

    If no paid API key is found for a candidate, it is skipped.
    The last entry in each preference list is always the free-tier fallback.
    """
    has_gemini = _has_gemini_key()
    has_anthropic = _has_anthropic_key()

    preferences = _MODEL_PREFERENCES.get(role, _MODEL_PREFERENCES["agent"])

    for model_id, needs_gemini, needs_anthropic in preferences:
        if needs_gemini and not has_gemini:
            continue
        if needs_anthropic and not has_anthropic:
            continue
        return model_id

    # Absolute fallback — Gemini free tier works without a paid key
    return _FREE_FALLBACK
