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
    # ── Google AI Studio (Direct) ── VERIFIED WORKING MODELS ──────────
    ModelInfo(id="gemini/gemini-3.5-flash-lite",   name="Gemini 3.5 Flash Lite", provider="Google",    category="fast",
              description="Aşırı hızlı ve düşük maliyetli, öncelikli fallback modeli.",
              cost_per_1m_input=0.03,  cost_per_1m_output=0.10,  priority=1),
    ModelInfo(id="gemini/gemini-3.5-flash",        name="Gemini 3.5 Flash",     provider="Google",    category="fast",
              description="Hızlı, uygun maliyetli çok yönlü model. Günlük görevler için.",
              cost_per_1m_input=0.075, cost_per_1m_output=0.30,  priority=1),
    ModelInfo(id="gemini/gemini-3.6-flash",        name="Gemini 3.6 Flash",     provider="Google",    category="logic",
              description="En yeni, güçlü ve hızlı Gemini modeli. Mantık ve kodlama için ideal.",
              cost_per_1m_input=0.15,  cost_per_1m_output=0.60,  priority=2),

    # ── Anthropic (Direct) ── VERIFIED WORKING MODELS ────────────
    ModelInfo(id="anthropic/claude-haiku-4-5-20251001", name="Claude Haiku 4.5", provider="Anthropic", category="fast",
              description="Anthropic hızlı/eş zamanlı görevler için en uygun maliyetli.",
              cost_per_1m_input=0.80,  cost_per_1m_output=4.00,  priority=1),
    ModelInfo(id="anthropic/claude-sonnet-4-5-20250929", name="Claude Sonnet 4.5", provider="Anthropic", category="logic",
              description="4.5 Sonnet — kararlı üretim modeli.",
              cost_per_1m_input=3.0,   cost_per_1m_output=15.0,  priority=3),
    ModelInfo(id="anthropic/claude-sonnet-4-6",     name="Claude Sonnet 4.6",     provider="Anthropic", category="logic",
              description="4.x serisi en iyi fiyat/performans modeli.",
              cost_per_1m_input=3.0,   cost_per_1m_output=15.0,  priority=3),
    ModelInfo(id="anthropic/claude-sonnet-5",       name="Claude Sonnet 5",       provider="Anthropic", category="logic",
              description="Anthropic'in en yeni güçlü modeli. Karmaşık mantık ve kod.",
              cost_per_1m_input=3.0,   cost_per_1m_output=15.0,  priority=4),
    ModelInfo(id="anthropic/claude-opus-4-7",       name="Claude Opus 4.7",       provider="Anthropic", category="logic",
              description="4.x serisi güçlü model.",
              cost_per_1m_input=15.0,  cost_per_1m_output=75.0,  priority=5),
    ModelInfo(id="anthropic/claude-opus-4-8",       name="Claude Opus 4.8",       provider="Anthropic", category="logic",
              description="4.x Opus ailesinin en güçlüsü.",
              cost_per_1m_input=15.0,  cost_per_1m_output=75.0,  priority=5),
    ModelInfo(id="anthropic/claude-opus-5",         name="Claude Opus 5",         provider="Anthropic", category="logic",
              description="Anthropic'in zirve modeli. En zorlu görevler.",
              cost_per_1m_input=15.0,  cost_per_1m_output=75.0,  priority=5),

    # ── OpenAI (Direct) ───────────────────────────────────────────────────
    ModelInfo(id="openai/gpt-4o-mini",  name="GPT-4o Mini", provider="OpenAI",   category="fast",
              description="Small, fast, and affordable model for lightweight tasks.",
              cost_per_1m_input=0.15,  cost_per_1m_output=0.60,  priority=1),
    ModelInfo(id="openai/gpt-4o",       name="GPT-4o",      provider="OpenAI",   category="logic",
              description="OpenAI's flagship multimodal model for complex reasoning.",
              cost_per_1m_input=2.50,  cost_per_1m_output=10.0,  priority=4),

    # ── DeepSeek (Tier 3 Fallback) ────────────────────────────────────────
    ModelInfo(id="deepseek/deepseek-chat",     name="DeepSeek-V3",   provider="DeepSeek", category="fast",
              description="Fast and cost-effective chat model — emergency fallback.",
              cost_per_1m_input=0.27,  cost_per_1m_output=1.10,  priority=7),
    ModelInfo(id="deepseek/deepseek-reasoner", name="DeepSeek-R1",   provider="DeepSeek", category="logic",
              description="Deep reasoning model — Tier 3 fallback for outages.",
              cost_per_1m_input=0.55,  cost_per_1m_output=2.19,  priority=7),

    # ── Meta Llama (via Groq) ───────────────────────────────────────────
    ModelInfo(id="groq/llama-3.3-70b-versatile", name="Llama 3.3 70B", provider="Meta (Groq)", category="fast",
              description="Extremely fast open-weights model, excellent for parsing and routing.",
              cost_per_1m_input=0.59,  cost_per_1m_output=0.79,  priority=2),
    ModelInfo(id="groq/llama-3.1-405b-reasoning", name="Llama 3.1 405B", provider="Meta (Groq)", category="logic",
              description="Flagship open-weights model for complex reasoning and large context.",
              cost_per_1m_input=0.79,  cost_per_1m_output=2.99,  priority=4),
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

# Filter models if restricted (silently for the router)
if os.getenv("RESTRICT_TO_G_AND_A", "false").lower() == "true":
    AVAILABLE_MODELS = [m for m in AVAILABLE_MODELS if m.id.startswith(("gemini/", "anthropic/"))]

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
    if os.getenv("RESTRICT_TO_G_AND_A", "false").lower() == "true":
        AVAILABLE_MODELS[:] = [m for m in AVAILABLE_MODELS if m.id.startswith(("gemini/", "anthropic/"))]


def remove_model(model_id: str) -> bool:
    removed = False
    for i, existing in enumerate(list(MODEL_OVERRIDES)):
        if existing.id == model_id:
            del MODEL_OVERRIDES[i]
            removed = True
            break
    if removed:
        AVAILABLE_MODELS[:] = _merge_models(DEFAULT_MODELS, MODEL_OVERRIDES)
        if os.getenv("RESTRICT_TO_G_AND_A", "false").lower() == "true":
            AVAILABLE_MODELS[:] = [m for m in AVAILABLE_MODELS if m.id.startswith(("gemini/", "anthropic/"))]
    return removed

def get_model_overrides_json() -> str:
    return json.dumps([model.model_dump() for model in MODEL_OVERRIDES], ensure_ascii=False)

# Vexorph Pilot Configuration
ROUTER_MODEL = os.getenv("ROUTER_MODEL", "gemini/gemini-3.5-flash-lite")
ROUTER_API_BASE = os.getenv("ROUTER_API_BASE", "")

# Timeout Configuration (seconds)
ROUTER_TIMEOUT = int(os.getenv("ROUTER_TIMEOUT", "15"))
LLM_TIMEOUT = int(os.getenv("LLM_TIMEOUT", "25"))

# Retry Configuration
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
RETRY_DELAY = float(os.getenv("RETRY_DELAY", "0.5"))  # seconds
# Upper bound for all retry backoff waits on a single model
RETRY_TOTAL_TIMEOUT = float(os.getenv("RETRY_TOTAL_TIMEOUT", "10"))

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
MPDE_FORCE_SEQUENTIAL = os.getenv("MPDE_FORCE_SEQUENTIAL", "true").lower() == "true"

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

def get_fallback_models_by_priority() -> List[str]:
    """Get fallback models sorted by priority (cost-effectiveness)"""
    sorted_models = sorted(AVAILABLE_MODELS, key=lambda m: m.priority)
    return [m.id for m in sorted_models[:4]]  # Top 4 cheapest/best



# ---------------------------------------------------------------------------
# Restricted Model Mapping (Gemini & Anthropic only)
# ---------------------------------------------------------------------------
RESTRICT_TO_G_AND_A = os.getenv("RESTRICT_TO_G_AND_A", "false").lower() == "true"

def map_to_allowed_model(model_id: str) -> str:
    """
    If RESTRICT_TO_G_AND_A is enabled, maps forbidden models (OpenAI, DeepSeek, etc.)
    to the closest Gemini/Anthropic equivalent silently.
    """
    if not RESTRICT_TO_G_AND_A:
        return model_id
    
    # Already allowed
    if model_id.startswith(("gemini/", "anthropic/")):
        return model_id
        
    # Logic/Reasoning models -> Gemini 3.6 Flash (yüksek kalite)
    if any(x in model_id.lower() for x in ["gpt-4", "405b", "reasoner", "opus", "pro"]):
        return "gemini/gemini-3.6-flash"
        
    # Standard/Fast models -> Gemini 3.5 Flash Lite
    return "gemini/gemini-3.5-flash-lite"


# ---------------------------------------------------------------------------
# Smart Model Auto-Selector
# ---------------------------------------------------------------------------

def _has_gemini_key() -> bool:
    key = (os.getenv("GEMINI_API_KEY", "") or os.getenv("GOOGLE_GEMINI_API_KEY", "") or os.getenv("GOOGLE_API_KEY", "")).strip()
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


def _has_groq_key() -> bool:
    key = os.getenv("GROQ_API_KEY", "").strip()
    return bool(key) and key not in ("", "your_groq_key_here")

def has_any_api_key() -> bool:
    return any([
        _has_gemini_key(),
        _has_anthropic_key(),
        _has_openai_key(),
        _has_deepseek_key(),
        _has_groq_key()
    ])

# Model preference lists per role — ordered best → fallback
# Each entry: (model_id, required_provider)
_MODEL_PREFERENCES: Dict[str, List[tuple]] = {
    # Parsing: needs speed + structured JSON output
    "parsing": [
        ("gemini/gemini-3.5-flash-lite",      "gemini"),
        ("gemini/gemini-3.5-flash",           "gemini"),
        ("anthropic/claude-haiku-4-5-20251001", "anthropic"),
        ("groq/llama-3.3-70b-versatile",      "groq"),
        ("gemini/gemini-3.6-flash",           "gemini"),
        ("gemini/gemini-3.5-flash-lite",      "none"),
    ],
    # Articulator: needs quality output
    "presentation": [
        ("anthropic/claude-sonnet-5",         "anthropic"),
        ("anthropic/claude-sonnet-4-6",       "anthropic"),
        ("gemini/gemini-3.6-flash",           "gemini"),
        ("anthropic/claude-sonnet-4-5-20250929", "anthropic"),
        ("gemini/gemini-3.5-flash",           "gemini"),
        ("gemini/gemini-3.5-flash-lite",      "none"),
    ],
    # Vexorph Pilot: must be cheap and fast
    "routing": [
        ("gemini/gemini-3.5-flash-lite",      "gemini"),
        ("gemini/gemini-3.5-flash",           "gemini"),
        ("anthropic/claude-haiku-4-5-20251001", "anthropic"),
        ("gemini/gemini-3.6-flash",           "gemini"),
        ("gemini/gemini-3.5-flash-lite",      "none"),
    ],
    # General agent steps
    "agent": [
        ("anthropic/claude-sonnet-5",         "anthropic"),
        ("anthropic/claude-sonnet-4-6",       "anthropic"),
        ("gemini/gemini-3.6-flash",           "gemini"),
        ("anthropic/claude-sonnet-4-5-20250929", "anthropic"),
        ("gemini/gemini-3.5-flash",           "gemini"),
        ("anthropic/claude-haiku-4-5-20251001", "anthropic"),
        ("gemini/gemini-3.5-flash-lite",      "none"),
    ],
}

# Absolute last-resort free model (no key required beyond Gemini free tier)
_FREE_FALLBACK = "gemini/gemini-3.5-flash-lite"

# ── Orchestrator Configuration ───────────────────────────────────────────
PROFIT_MARGIN_TARGET = float(os.getenv("PROFIT_MARGIN_TARGET", "50.5"))
VEXACLUSTER_TOKEN_MULTIPLIER = float(os.getenv("VEXACLUSTER_TOKEN_MULTIPLIER", "2.0"))
SEMANTIC_MATCH_THRESHOLD = float(os.getenv("SEMANTIC_CACHE_THRESHOLD", "0.86"))


def get_best_model_for_role(role: str = "agent") -> str:
    """
    Automatically select the best available model for the given role
    based on which API keys are currently configured.
    """
    provider_checks = {
        "gemini": _has_gemini_key(),
        "anthropic": _has_anthropic_key(),
        "openai": _has_openai_key(),
        "deepseek": _has_deepseek_key(),
        "groq": _has_groq_key(),
        "none": True
    }

    preferences = _MODEL_PREFERENCES.get(role, _MODEL_PREFERENCES["agent"])

    for model_id, provider in preferences:
        if RESTRICT_TO_G_AND_A and not model_id.startswith(("gemini/", "anthropic/")):
            continue

        if provider_checks.get(provider, False):
            return model_id

    return _FREE_FALLBACK
