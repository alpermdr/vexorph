"""
smart_orchestrator.py
─────────────────────
Vexorph Maliyet Odaklı Akıllı LLM Orkestratörü
(Cost-Focused Smart LLM Orchestrator)

Core Principles:
  1. Just-Enough Intelligence — Route to cheapest capable model
  2. %50.5 gross profit margin target
  3. VexaCluster 2x token multiplier for MPDE operations
  4. Semantic cache targeting 24.3% hit rate (0.86 match threshold)
  5. Cross-provider resilience (Google → Anthropic → DeepSeek)
  6. Hard/Soft fail classification with exponential backoff
"""

import os
import re
import time
import json
from typing import Dict, Any, List, Optional
from enum import Enum
from logging_config import logger


# ── Model Tiers ────────────────────────────────────────────────────────────

class ModelTier(Enum):
    TIER_1_ECONOMIC = "tier_1_economic"
    TIER_2_PERFORMANCE = "tier_2_performance"
    TIER_3_FALLBACK = "tier_3_fallback"


class TaskComplexity(Enum):
    SIMPLE = "simple"
    MODERATE = "moderate"
    COMPLEX = "complex"


# ── Tier Model Lists ──────────────────────────────────────────────────────

TIER_1_MODELS = [
    "groq/llama-3.3-70b-versatile",
    "gemini/gemini-2.5-flash-lite",
    "gemini/gemini-2.5-flash",
    "gemini/gemini-2.0-flash",
]

TIER_2_MODELS = [
    "anthropic/claude-4.7-opus",
    "groq/llama-3.1-405b-reasoning",
    "anthropic/claude-4.6",
    "anthropic/claude-3-5-sonnet-20241022",
    "openai/gpt-4o",
    "anthropic/claude-3-7-sonnet-20250219",
    "gemini/gemini-2.5-pro",
]

TIER_3_MODELS = [
    "deepseek/deepseek-reasoner",
    "deepseek/deepseek-chat",
    "anthropic/claude-3-5-haiku-20241022",
    "gemini/gemini-1.5-flash",
]


# ── Pattern Detection ─────────────────────────────────────────────────────

GREETING_PATTERNS = re.compile(
    r"^(merhaba|selam|hi|hello|hey|naber|nasılsın|günaydın|iyi\s?(akşamlar|günler)|sa|good\s?(morning|evening|afternoon))\b",
    re.IGNORECASE,
)

SIMPLE_QA_PATTERNS = re.compile(
    r"^(ne\s?(zaman|kadar)|nedir|kimdir|what\s+is|who\s+is|when\s+(is|was|did)|how\s+many|how\s+much|kaç)",
    re.IGNORECASE,
)

COMPLEX_KEYWORDS = [
    "implement", "architect", "design", "refactor", "optimize",
    "microservice", "rag", "pipeline", "orchestrat", "deploy",
    "debug", "algorithm", "data structure", "machine learning",
    "class ", "function ", "def ", "import ", "async ",
    "```", "code", "kod yaz", "geliştir", "mimari",
    "analiz et", "karşılaştır", "evaluate", "benchmark",
    "docker", "kubernetes", "ci/cd", "database schema",
]


# ── Config Constants ──────────────────────────────────────────────────────

def _env_float(name: str, default: float) -> float:
    try:
        return float(os.getenv(name, str(default)))
    except ValueError:
        return default


PROFIT_MARGIN_TARGET = _env_float("PROFIT_MARGIN_TARGET", 50.5) / 100.0
VEXACLUSTER_TOKEN_MULTIPLIER = _env_float("VEXACLUSTER_TOKEN_MULTIPLIER", 2.0)
SEMANTIC_MATCH_THRESHOLD = _env_float("SEMANTIC_CACHE_THRESHOLD", 0.86)


# ══════════════════════════════════════════════════════════════════════════
#  Smart Orchestrator
# ══════════════════════════════════════════════════════════════════════════

class SmartOrchestrator:
    """Central intelligence for cost-optimised LLM routing."""

    def __init__(self):
        self.total_queries = 0
        self.tier_distribution = {"tier_1": 0, "tier_2": 0, "tier_3": 0}
        self.cache_hits = 0
        self.cache_misses = 0
        self._start_time = time.time()
        logger.info("🧠 Smart Orchestrator initialised — Just-Enough Intelligence active")

    # ── Task Classification ───────────────────────────────────────────────

    def classify_complexity(
        self, query: str, has_code: bool = False,
        word_count: int = 0, complexity_score: int = 0,
    ) -> TaskComplexity:
        q = query.lower().strip()

        if GREETING_PATTERNS.match(q):
            return TaskComplexity.SIMPLE

        if word_count < 15 and not has_code and complexity_score <= 3:
            return TaskComplexity.SIMPLE

        if SIMPLE_QA_PATTERNS.match(q) and word_count < 30:
            return TaskComplexity.SIMPLE

        complex_hits = sum(1 for kw in COMPLEX_KEYWORDS if kw in q)

        if has_code or complex_hits >= 3 or complexity_score >= 7:
            return TaskComplexity.COMPLEX

        if complex_hits >= 1 or complexity_score >= 5 or word_count > 80:
            return TaskComplexity.MODERATE

        return TaskComplexity.SIMPLE

    # ── Model Selection ───────────────────────────────────────────────────

    def select_model_tier(
        self, complexity: TaskComplexity, cost_sensitivity: int = 50,
    ) -> ModelTier:
        if cost_sensitivity <= 33:
            return ModelTier.TIER_1_ECONOMIC
        if cost_sensitivity >= 67:
            if complexity in (TaskComplexity.COMPLEX, TaskComplexity.MODERATE):
                return ModelTier.TIER_2_PERFORMANCE
            return ModelTier.TIER_1_ECONOMIC
        # Balanced (34-66)
        if complexity == TaskComplexity.COMPLEX:
            return ModelTier.TIER_2_PERFORMANCE
        return ModelTier.TIER_1_ECONOMIC

    @staticmethod
    def get_tier_models(tier: ModelTier) -> List[str]:
        return {
            ModelTier.TIER_1_ECONOMIC: list(TIER_1_MODELS),
            ModelTier.TIER_2_PERFORMANCE: list(TIER_2_MODELS),
            ModelTier.TIER_3_FALLBACK: list(TIER_3_MODELS),
        }.get(tier, list(TIER_1_MODELS))

    def get_primary_model(self, tier: ModelTier) -> str:
        models = self.get_tier_models(tier)
        return models[0] if models else "gemini/gemini-2.5-flash-lite"

    def build_full_fallback_chain(self, primary_tier: ModelTier) -> List[str]:
        chain: List[str] = []
        seen = set()
        all_tiers = [primary_tier] + [
            t for t in ModelTier if t != primary_tier
        ]
        for tier in all_tiers:
            for m in self.get_tier_models(tier):
                if m not in seen:
                    chain.append(m)
                    seen.add(m)
        return chain

    # ── Main Route Decision ───────────────────────────────────────────────

    def route(
        self, query: str, has_code: bool = False, word_count: int = 0,
        complexity_score: int = 0, cost_sensitivity: int = 50,
        is_cluster_operation: bool = False,
    ) -> Dict[str, Any]:
        self.total_queries += 1

        complexity = self.classify_complexity(
            query, has_code, word_count, complexity_score,
        )
        tier = self.select_model_tier(complexity, cost_sensitivity)
        primary_model = self.get_primary_model(tier)
        fallback_chain = self.build_full_fallback_chain(tier)

        # Track distribution
        tier_key = {
            ModelTier.TIER_1_ECONOMIC: "tier_1",
            ModelTier.TIER_2_PERFORMANCE: "tier_2",
            ModelTier.TIER_3_FALLBACK: "tier_3",
        }.get(tier, "tier_1")
        self.tier_distribution[tier_key] += 1

        token_multiplier = VEXACLUSTER_TOKEN_MULTIPLIER if is_cluster_operation else 1.0

        decision = {
            "complexity": complexity.value,
            "tier": tier.value,
            "primary_model": primary_model,
            "fallback_chain": fallback_chain,
            "token_multiplier": token_multiplier,
            "is_cluster_operation": is_cluster_operation,
            "skip_router": complexity == TaskComplexity.SIMPLE,
            "reasoning": self._reasoning(complexity, tier, primary_model, is_cluster_operation),
        }

        logger.info(
            f"🧠 Orchestrator: {complexity.value} → {tier.value} → {primary_model} "
            f"(multiplier: {token_multiplier}x, skip_router: {decision['skip_router']})"
        )
        return decision

    @staticmethod
    def _reasoning(complexity, tier, model, is_cluster):
        parts = []
        if complexity == TaskComplexity.SIMPLE:
            parts.append("Basit görev → ekonomik model yeterli (Tier 1)")
        elif complexity == TaskComplexity.MODERATE:
            parts.append("Orta karmaşıklık → dengeli model")
        else:
            parts.append("Karmaşık görev → performans modeli (Tier 2)")
        parts.append(f"Model: {model}")
        if is_cluster:
            parts.append(f"⚡ VexaCluster 2x çarpan aktif")
        return " | ".join(parts)

    # ── Cost Info Builder ─────────────────────────────────────────────────

    @staticmethod
    def build_cost_info(
        model_used: str, input_tokens: int = 0, output_tokens: int = 0,
        cost: float = 0.0, token_multiplier: float = 1.0,
        from_cache: bool = False,
    ) -> Dict[str, Any]:
        total_tokens = input_tokens + output_tokens
        billed_tokens = int(total_tokens * token_multiplier)

        if cost > 0 and PROFIT_MARGIN_TARGET < 1.0:
            revenue = cost / (1.0 - PROFIT_MARGIN_TARGET)
            profit = revenue - cost
            margin_pct = round(profit / revenue * 100, 2) if revenue else 0
        else:
            revenue = profit = 0.0
            margin_pct = 0.0

        return {
            "model": model_used,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
            "billed_tokens": billed_tokens,
            "token_multiplier": token_multiplier,
            "cost_usd": round(cost, 6),
            "revenue_usd": round(revenue, 6),
            "profit_usd": round(profit, 6),
            "margin_pct": margin_pct,
            "margin_target_pct": round(PROFIT_MARGIN_TARGET * 100, 1),
            "from_cache": from_cache,
            "timestamp": time.time(),
        }

    # ── Cache Tracking ────────────────────────────────────────────────────

    def track_cache_hit(self):
        self.cache_hits += 1

    def track_cache_miss(self):
        self.cache_misses += 1

    @property
    def cache_hit_rate(self) -> float:
        total = self.cache_hits + self.cache_misses
        return (self.cache_hits / total * 100) if total > 0 else 0.0

    # ── Stats ─────────────────────────────────────────────────────────────

    def get_stats(self) -> Dict[str, Any]:
        return {
            "uptime_seconds": round(time.time() - self._start_time, 1),
            "total_queries": self.total_queries,
            "tier_distribution": dict(self.tier_distribution),
            "cache": {
                "hits": self.cache_hits,
                "misses": self.cache_misses,
                "hit_rate_pct": round(self.cache_hit_rate, 1),
                "target_hit_rate_pct": 24.3,
            },
            "config": {
                "profit_margin_target": f"{PROFIT_MARGIN_TARGET * 100}%",
                "vexacluster_multiplier": VEXACLUSTER_TOKEN_MULTIPLIER,
                "semantic_threshold": SEMANTIC_MATCH_THRESHOLD,
                "mpde_parallelism": int(os.getenv("MPDE_PARALLELISM", "3")),
            },
        }


# ── Global Singleton ──────────────────────────────────────────────────────

smart_orchestrator = SmartOrchestrator()
