import json
import time
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
from collections import defaultdict

class PerformanceTracker:
    """Track model performance and learn from usage patterns"""
    
    def __init__(self, db_path: str = "performance_data.json"):
        self.db_path = Path(db_path)
        self.data = self._load_data()
        self._dirty_count = 0
        self._last_flush = time.time()
        self._flush_every = 20
        self._flush_interval = 5.0
    
    def _load_data(self) -> Dict:
        """Load performance data from file"""
        if self.db_path.exists():
            try:
                with open(self.db_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        
        return {
            "model_stats": {}, # Use plain dict to avoid JSON serialization issues
            "feedback": [],
            "last_updated": None
        }
    
    def _save_data(self):
        """Save performance data to file"""
        self.data["last_updated"] = datetime.now().isoformat()
        try:
            # We must ensure the data is JSON serializable
            # Plain dicts are fine, defaultdicts need conversion
            with open(self.db_path, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            from logging_config import logger
            logger.error(f"Failed to save performance data: {str(e)}")

    def _maybe_flush(self):
        now = time.time()
        if self._dirty_count >= self._flush_every or (now - self._last_flush) >= self._flush_interval:
            self._dirty_count = 0
            self._last_flush = now
            self._save_data()
    
    def track_request(
        self, 
        model_id: str, 
        success: bool, 
        cost: float = 0.0,
        response_time: float = 0.0,
        task_type: str = "general",
        domain: str = "general"
    ):
        """Track a model request"""
        if model_id not in self.data["model_stats"]:
            self.data["model_stats"][model_id] = {
                "total_calls": 0,
                "successful_calls": 0,
                "failed_calls": 0,
                "total_cost": 0.0,
                "avg_response_time": 0.0,
                "task_type_success": {},
                "domain_success": {}
            }
            
        stats = self.data["model_stats"][model_id]
        
        stats["total_calls"] += 1
        if success:
            stats["successful_calls"] += 1
            
            # Use get and set for nested dicts
            t_success = stats.get("task_type_success", {})
            t_success[task_type] = t_success.get(task_type, 0) + 1
            stats["task_type_success"] = t_success
            
            d_success = stats.get("domain_success", {})
            d_success[domain] = d_success.get(domain, 0) + 1
            stats["domain_success"] = d_success
        else:
            stats["failed_calls"] += 1
        
        stats["total_cost"] += cost
        
        # Update average response time
        if response_time > 0:
            current_avg = stats["avg_response_time"]
            total = stats["total_calls"]
            stats["avg_response_time"] = (current_avg * (total - 1) + response_time) / total
        
        self._dirty_count += 1
        self._maybe_flush()
    
    def add_feedback(
        self, 
        model_id: str, 
        prompt: str, 
        rating: int,  # 1 = 👎, 5 = 👍
        task_type: str = "general"
    ):
        """Add user feedback"""
        self.data["feedback"].append({
            "model_id": model_id,
            "prompt_preview": prompt[:100],
            "rating": rating,
            "task_type": task_type,
            "timestamp": datetime.now().isoformat()
        })
        self._dirty_count += 1
        self._maybe_flush()
    
    def get_best_model_for_task(self, task_type: str, domain: str = "general") -> Optional[str]:
        """Get best performing model for a specific task type"""
        candidates = {}
        
        for model_id, stats in self.data["model_stats"].items():
            task_success = stats["task_type_success"].get(task_type, 0)
            if task_success > 0:
                success_rate = stats["successful_calls"] / max(stats["total_calls"], 1)
                candidates[model_id] = success_rate * task_success  # Weight by both rate and volume
        
        if candidates:
            return max(candidates, key=candidates.get)
        
        return None
    
    def get_model_stats(self, model_id: str) -> Dict[str, Any]:
        """Get statistics for a specific model"""
        stats = self.data["model_stats"].get(model_id, {})
        
        total = stats.get("total_calls", 0)
        success = stats.get("successful_calls", 0)
        success_rate = (success / total * 100) if total > 0 else 0
        
        return {
            "total_calls": total,
            "success_rate": f"{success_rate:.2f}%",
            "total_cost": f"${stats.get('total_cost', 0):.6f}",
            "avg_response_time": f"{stats.get('avg_response_time', 0):.2f}s",
            "best_for_tasks": [
                task for task, count in sorted(
                    stats.get("task_type_success", {}).items(),
                    key=lambda x: x[1],
                    reverse=True
                )[:3]
            ]
        }
    
    def get_all_stats(self) -> Dict[str, Any]:
        """Get summary statistics for all models"""
        summary = {}
        for model_id in self.data["model_stats"].keys():
            summary[model_id] = self.get_model_stats(model_id)
        return summary


# Global performance tracker
performance_tracker = PerformanceTracker()
