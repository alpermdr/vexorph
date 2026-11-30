from smart_orchestrator import ModelTier, TaskComplexity, smart_orchestrator


def test_simple_greeting_bypasses_router():
    decision = smart_orchestrator.route(
        query="Merhaba Vexorph, nasılsın?", word_count=4
    )

    assert decision["complexity"] == TaskComplexity.SIMPLE.value
    assert decision["tier"] == ModelTier.TIER_1_ECONOMIC.value
    assert decision["skip_router"] is True


def test_complex_query_uses_performance_tier():
    decision = smart_orchestrator.route(
        query="Build a microservice architecture using a RAG pipeline.",
        has_code=True,
        word_count=10,
        complexity_score=8,
    )

    assert decision["complexity"] == TaskComplexity.COMPLEX.value
    assert decision["tier"] == ModelTier.TIER_2_PERFORMANCE.value


def test_cost_sensitivity_thresholds():
    economic = smart_orchestrator.select_model_tier(
        TaskComplexity.COMPLEX, cost_sensitivity=10
    )
    balanced = smart_orchestrator.select_model_tier(
        TaskComplexity.COMPLEX, cost_sensitivity=50
    )
    quality = smart_orchestrator.select_model_tier(
        TaskComplexity.COMPLEX, cost_sensitivity=100
    )

    assert economic == ModelTier.TIER_1_ECONOMIC
    assert balanced == ModelTier.TIER_2_PERFORMANCE
    assert quality == ModelTier.TIER_2_PERFORMANCE


def test_cluster_multiplier_and_margin():
    decision = smart_orchestrator.route(
        query="Marketplace Projesi", is_cluster_operation=True
    )
    info = smart_orchestrator.build_cost_info(
        model_used=decision["primary_model"],
        input_tokens=500,
        output_tokens=500,
        cost=0.005,
        token_multiplier=decision["token_multiplier"],
    )

    assert decision["token_multiplier"] == 2.0
    assert info["billed_tokens"] == 2000
    assert info["margin_pct"] >= 50.0


def test_cache_hit_has_zero_cost():
    info = smart_orchestrator.build_cost_info(
        model_used="gemini-flash", from_cache=True
    )

    assert info["from_cache"] is True
    assert info["billed_tokens"] == 0
    assert info["cost_usd"] == 0.0


def test_fallback_chain_contains_tier_three():
    chain = smart_orchestrator.build_full_fallback_chain(
        ModelTier.TIER_1_ECONOMIC
    )

    assert chain[0] == "gemini/gemini-3.5-flash-lite"
    assert "deepseek/deepseek-reasoner" in chain
