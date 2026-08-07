import sys
import os
import json
import asyncio
from unittest.mock import MagicMock, patch

# Add current directory to path
sys.path.append(os.getcwd())

from smart_orchestrator import smart_orchestrator, ModelTier, TaskComplexity
from token_manager import init_token_table, reset_usage, get_usage
from prompt_analyzer import prompt_analyzer

async def run_tests():
    print("🚀 Starting Vexorph Orchestrator Logic Test...\n")
    
    # Initialize DB for testing
    init_token_table()
    reset_usage("test_user")
    
    # ── Test 1: Simple Query Routing ─────────────────────────────────────
    print("Test 1: Simple Greeting Routing")
    query_1 = "Merhaba Vexorph, nasılsın?"
    decision_1 = smart_orchestrator.route(query=query_1, word_count=len(query_1.split()))
    
    print(f"  Input: '{query_1}'")
    print(f"  Complexity: {decision_1['complexity']}")
    print(f"  Tier: {decision_1['tier']}")
    print(f"  Primary Model: {decision_1['primary_model']}")
    print(f"  Bypass Router: {decision_1['skip_router']}")
    
    assert decision_1['complexity'] == TaskComplexity.SIMPLE.value
    assert decision_1['tier'] == ModelTier.TIER_1_ECONOMIC.value
    assert decision_1['skip_router'] == True
    print("  ✅ PASS: Simple greeting correctly routed to Tier 1 and bypassed router.\n")

    # ── Test 2: Complex Architecture Routing ─────────────────────────────
    print("Test 2: Complex Architecture Routing")
    query_2 = "Build a microservice architecture using Python and RAG pipeline with Redis cache."
    decision_2 = smart_orchestrator.route(
        query=query_2, 
        has_code=True, 
        word_count=len(query_2.split()), 
        complexity_score=8
    )
    
    print(f"  Input: '{query_2}'")
    print(f"  Complexity: {decision_2['complexity']}")
    print(f"  Tier: {decision_2['tier']}")
    print(f"  Primary Model: {decision_2['primary_model']}")
    print(f"  Bypass Router: {decision_2['skip_router']}")
    
    assert decision_2['complexity'] == TaskComplexity.COMPLEX.value
    assert decision_2['tier'] == ModelTier.TIER_2_PERFORMANCE.value
    print("  ✅ PASS: Complex technical query correctly routed to Tier 2.\n")

    # ── Test 3: VexaCluster (MPDE) 2x Multiplier ────────────────────────
    print("Test 3: VexaCluster 2x Multiplier & Token Economy")
    is_cluster = True
    decision_3 = smart_orchestrator.route(query="Marketplace Project", is_cluster_operation=is_cluster)
    
    raw_tokens = 1000
    cost_info = smart_orchestrator.build_cost_info(
        model_used=decision_3['primary_model'],
        input_tokens=500,
        output_tokens=500,
        cost=0.005,
        token_multiplier=decision_3['token_multiplier']
    )
    
    print(f"  Cluster Op: {decision_3['is_cluster_operation']}")
    print(f"  Multiplier: {decision_3['token_multiplier']}x")
    print(f"  Raw Tokens: {cost_info['total_tokens']}")
    print(f"  Billed Tokens: {cost_info['billed_tokens']}")
    print(f"  Profit Margin: {cost_info['margin_pct']}% (Target: {cost_info['margin_target_pct']}%)")
    
    assert decision_3['token_multiplier'] == 2.0
    assert cost_info['billed_tokens'] == 2000
    assert cost_info['margin_pct'] >= 50.0
    print("  ✅ PASS: 2x multiplier applied and profit margin targets calculated.\n")

    # ── Test 4: Semantic Cache Hit Cost ─────────────────────────────────
    print("Test 4: Semantic Cache ($0 Cost Verification)")
    from main import Message
    
    # Mock behavior of a cache hit
    cached_cost_info = smart_orchestrator.build_cost_info(
        model_used="gemini-flash",
        input_tokens=0,
        output_tokens=0,
        cost=0.0,
        from_cache=True
    )
    
    print(f"  From Cache: {cached_cost_info['from_cache']}")
    print(f"  Billed Tokens: {cached_cost_info['billed_tokens']}")
    print(f"  Cost USD: {cached_cost_info['cost_usd']}")
    
    assert cached_cost_info['from_cache'] == True
    assert cached_cost_info['billed_tokens'] == 0
    print("  ✅ PASS: Cache hits result in $0 cost and 0 billed tokens.\n")

    # ── Test 5: Fallback Resilience ─────────────────────────────────────
    print("Test 5: Fallback Chain Resilience")
    chain = smart_orchestrator.build_full_fallback_chain(ModelTier.TIER_1_ECONOMIC)
    
    print(f"  Tier 1 Primary: {chain[0]}")
    print(f"  DeepSeek Backup in chain: {'deepseek/deepseek-reasoner' in chain}")
    
    assert chain[0] == "gemini/gemini-2.5-flash-lite"
    assert 'deepseek/deepseek-reasoner' in chain
    print("  ✅ PASS: Failover chain includes emergency Tier 3 models (DeepSeek).\n")

    # ── Final Stats ─────────────────────────────────────────────────────
    stats = smart_orchestrator.get_stats()
    print("📊 Orchestrator Final Stats:")
    print(json.dumps(stats, indent=2))
    
    print("\n✨ ALL ORCHESTRATOR LOGIC TESTS PASSED SUCCESSFULLY!")

if __name__ == "__main__":
    asyncio.run(run_tests())
