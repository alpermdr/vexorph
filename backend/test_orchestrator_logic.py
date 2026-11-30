import asyncio
import json
import os
import sys

sys.path.append(os.getcwd())

from smart_orchestrator import ModelTier, TaskComplexity, smart_orchestrator


async def run_tests():
    print("Vexorph orchestrator logic test\n")

    query_1 = "Merhaba Vexorph, nasılsın?"
    decision_1 = smart_orchestrator.route(
        query=query_1, word_count=len(query_1.split())
    )
    assert decision_1["complexity"] == TaskComplexity.SIMPLE.value
    assert decision_1["tier"] == ModelTier.TIER_1_ECONOMIC.value
    assert decision_1["skip_router"] is True
    print("PASS: basit selamlama Tier 1 ve router bypass\n")

    query_2 = (
        "Build a microservice architecture using Python and RAG pipeline "
        "with Redis cache."
    )
    decision_2 = smart_orchestrator.route(
        query=query_2,
        has_code=True,
        word_count=len(query_2.split()),
        complexity_score=8,
    )
    assert decision_2["complexity"] == TaskComplexity.COMPLEX.value
    assert decision_2["tier"] == ModelTier.TIER_2_PERFORMANCE.value
    print("PASS: karmasik teknik sorgu Tier 2\n")

    decision_3 = smart_orchestrator.route(
        query="Marketplace Project", is_cluster_operation=True
    )
    cost_info = smart_orchestrator.build_cost_info(
        model_used=decision_3["primary_model"],
        input_tokens=500,
        output_tokens=500,
        cost=0.005,
        token_multiplier=decision_3["token_multiplier"],
    )
    assert decision_3["token_multiplier"] == 2.0
    assert cost_info["billed_tokens"] == 2000
    assert cost_info["margin_pct"] >= 50.0
    print("PASS: VexaCluster 2x carpani ve marj\n")

    cached_cost_info = smart_orchestrator.build_cost_info(
        model_used="gemini-flash",
        from_cache=True,
    )
    assert cached_cost_info["from_cache"] is True
    assert cached_cost_info["billed_tokens"] == 0
    assert cached_cost_info["cost_usd"] == 0.0
    print("PASS: cache hit maliyeti sifir\n")

    chain = smart_orchestrator.build_full_fallback_chain(
        ModelTier.TIER_1_ECONOMIC
    )
    assert chain[0] == "gemini/gemini-3.5-flash-lite"
    assert "deepseek/deepseek-reasoner" in chain
    print("PASS: fallback zinciri Tier 3 yedeğini içeriyor\n")

    print(json.dumps(smart_orchestrator.get_stats(), indent=2))
    print("\nTUM ORCHESTRATOR TESTLERI GECTI")


if __name__ == "__main__":
    asyncio.run(run_tests())
