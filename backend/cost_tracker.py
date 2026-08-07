import os
from typing import Dict, Any, Optional
from datetime import datetime
from collections import defaultdict

from config import get_available_models
from logging_config import logger

# Orchestrator constants
PROFIT_MARGIN_TARGET = float(os.getenv("PROFIT_MARGIN_TARGET", "50.5")) / 100.0
VEXACLUSTER_TOKEN_MULTIPLIER = float(os.getenv("VEXACLUSTER_TOKEN_MULTIPLIER", "2.0"))

class CostTracker:
    """Track token usage and costs across different models"""
    
    def __init__(self):
        self.session_start = datetime.now()
        self.usage_stats = defaultdict(lambda: {
            "calls": 0,
            "input_tokens": 0,
            "output_tokens": 0,
            "total_cost": 0.0
        })
        self.total_requests = 0
        self.failed_requests = 0
        
        # Initialize pricing from config
        self.MODEL_COSTS = {
            model.id: {"input": model.cost_per_1m_input, "output": model.cost_per_1m_output}
            for model in get_available_models()
        }

    def refresh_model_costs(self):
        self.MODEL_COSTS = {
            model.id: {"input": model.cost_per_1m_input, "output": model.cost_per_1m_output}
            for model in get_available_models()
        }
    
    def track_usage(self, model_id: str, usage: Dict[str, int]) -> Dict[str, Any]:
        """Track usage and calculate cost for a model call"""
        input_tokens = usage.get("prompt_tokens", 0)
        output_tokens = usage.get("completion_tokens", 0)
        
        # Get pricing for the model
        if model_id not in self.MODEL_COSTS:
            logger.warning(f"Pricing missing for model: {model_id}. Reloading costs from config...")
            self.refresh_model_costs()
            
        pricing = self.MODEL_COSTS.get(model_id, {"input": 0.0, "output": 0.0})
        if pricing["input"] == 0 and pricing["output"] == 0:
            logger.error(f"Cost calculation failed: No pricing found for {model_id} even after reload.")
        
        # Calculate cost (per million tokens)
        input_cost = (input_tokens / 1_000_000) * pricing["input"]
        output_cost = (output_tokens / 1_000_000) * pricing["output"]
        total_cost = input_cost + output_cost
        
        # Update stats
        stats = self.usage_stats[model_id]
        stats["calls"] += 1
        stats["input_tokens"] += input_tokens
        stats["output_tokens"] += output_tokens
        stats["total_cost"] += total_cost
        
        self.total_requests += 1
        
        # Profit margin calculation
        if total_cost > 0 and PROFIT_MARGIN_TARGET < 1.0:
            revenue = total_cost / (1.0 - PROFIT_MARGIN_TARGET)
            profit = revenue - total_cost
            margin_pct = round(profit / revenue * 100, 2) if revenue else 0
        else:
            revenue = profit = 0.0
            margin_pct = 0.0

        return {
            "model": model_id,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "cost": round(total_cost, 6),
            "cost_usd": f"${total_cost:.6f}",
            "revenue_usd": round(revenue, 6),
            "profit_usd": round(profit, 6),
            "margin_pct": margin_pct,
        }
    
    def estimate_cost(self, model_id: str, estimated_input_tokens: int, estimated_output_tokens: int) -> float:
        """Estimate cost before making a call"""
        pricing = self.MODEL_COSTS.get(model_id, {"input": 0, "output": 0})
        input_cost = (estimated_input_tokens / 1_000_000) * pricing["input"]
        output_cost = (estimated_output_tokens / 1_000_000) * pricing["output"]
        return input_cost + output_cost
    
    def track_cluster_usage(self, model_id: str, usage: Dict[str, int]) -> Dict[str, Any]:
        """Track usage for VexaCluster/MPDE with 2x token multiplier."""
        result = self.track_usage(model_id, usage)
        billed_tokens = int((result["input_tokens"] + result["output_tokens"]) * VEXACLUSTER_TOKEN_MULTIPLIER)
        result["billed_tokens"] = billed_tokens
        result["token_multiplier"] = VEXACLUSTER_TOKEN_MULTIPLIER
        result["is_cluster"] = True
        return result

    def track_failure(self):
        """Track a failed request"""
        self.failed_requests += 1
        self.total_requests += 1
    
    def get_session_stats(self) -> Dict[str, Any]:
        """Get statistics for the current session"""
        total_cost = sum(stats["total_cost"] for stats in self.usage_stats.values())
        total_tokens = sum(
            stats["input_tokens"] + stats["output_tokens"] 
            for stats in self.usage_stats.values()
        )
        
        success_rate = (
            (self.total_requests - self.failed_requests) / self.total_requests * 100
            if self.total_requests > 0 else 0
        )
        
        return {
            "session_duration": str(datetime.now() - self.session_start),
            "total_requests": self.total_requests,
            "successful_requests": self.total_requests - self.failed_requests,
            "failed_requests": self.failed_requests,
            "success_rate": f"{success_rate:.2f}%",
            "total_tokens": total_tokens,
            "total_cost": round(total_cost, 6),
            "total_cost_usd": f"${total_cost:.6f}",
            "models_used": len(self.usage_stats),
            "by_model": dict(self.usage_stats)
        }
    
    def get_cheapest_model(self, category: Optional[str] = None) -> str:
        """Get the cheapest model, optionally filtered by category"""
        # For simplicity, return the cheapest overall
        # In production, you'd filter by category from config
        cheapest = min(
            self.MODEL_COSTS.items(),
            key=lambda x: x[1]["input"] + x[1]["output"]
        )
        return cheapest[0]
    
    def reset(self):
        """Reset all statistics"""
        self.session_start = datetime.now()
        self.usage_stats.clear()
        self.total_requests = 0
        self.failed_requests = 0


# Global cost tracker instance
cost_tracker = CostTracker()
