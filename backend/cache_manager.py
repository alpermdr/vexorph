import hashlib
import json
import time
from typing import Optional, Dict, Any
from collections import OrderedDict

class LRUCache:
    """Simple LRU cache implementation"""
    def __init__(self, max_size: int = 100):
        self.cache = OrderedDict()
        self.max_size = max_size
        self.hits = 0
        self.misses = 0
    
    def get(self, key: str) -> Optional[Any]:
        if key in self.cache:
            self.hits += 1
            # Move to end (most recently used)
            self.cache.move_to_end(key)
            value, timestamp, ttl = self.cache[key]
            
            # Check if expired
            if ttl and (time.time() - timestamp) > ttl:
                self.cache.pop(key, None)
                self.misses += 1
                return None
            
            return value
        
        self.misses += 1
        return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None):
        if key in self.cache:
            self.cache.move_to_end(key)
        
        self.cache[key] = (value, time.time(), ttl)
        
        # Remove oldest if over capacity
        if len(self.cache) > self.max_size:
            self.cache.popitem(last=False)
    
    def get_stats(self) -> Dict[str, Any]:
        total = self.hits + self.misses
        hit_rate = (self.hits / total * 100) if total > 0 else 0
        return {
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate": f"{hit_rate:.2f}%",
            "size": len(self.cache),
            "max_size": self.max_size
        }
    
    def clear(self):
        self.cache.clear()
        self.hits = 0
        self.misses = 0


class CacheManager:
    """Manages caching for router decisions and LLM responses"""
    
    def __init__(self, router_cache_size: int = 100, response_cache_size: int = 50):
        self.router_cache = LRUCache(router_cache_size)
        self.response_cache = LRUCache(response_cache_size)
    
    @staticmethod
    def generate_key(messages: list, model_id: Optional[str] = None) -> str:
        """Generate cache key from messages and optional model ID"""
        # Convert messages to JSON string for hashing
        content = json.dumps(messages, sort_keys=True)
        if model_id:
            content += model_id
        
        return hashlib.sha256(content.encode()).hexdigest()
    
    def get_router_decision(self, user_query: str, router_model: Optional[str] = None, cost_sensitivity: int = 50) -> Optional[Dict[str, Any]]:
        """Get cached router decision"""
        context = f"{user_query}|{router_model}|{cost_sensitivity}"
        key = hashlib.sha256(context.encode()).hexdigest()
        return self.router_cache.get(key)
    
    def cache_router_decision(self, user_query: str, decision: Dict[str, Any], router_model: Optional[str] = None, cost_sensitivity: int = 50, ttl: int = 3600):
        """Cache router decision (default 1 hour TTL)"""
        context = f"{user_query}|{router_model}|{cost_sensitivity}"
        key = hashlib.sha256(context.encode()).hexdigest()
        self.router_cache.set(key, decision, ttl)
    
    def get_response(self, messages: list, model_id: str) -> Optional[str]:
        """Get cached LLM response"""
        key = self.generate_key(messages, model_id)
        result = self.response_cache.get(key)
        return result if result else None
    
    def cache_response(self, messages: list, model_id: str, response: str, ttl: int = 1800):
        """Cache LLM response (default 30 min TTL)"""
        key = self.generate_key(messages, model_id)
        self.response_cache.set(key, response, ttl)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        return {
            "router_cache": self.router_cache.get_stats(),
            "response_cache": self.response_cache.get_stats()
        }
    
    def clear_all(self):
        """Clear all caches"""
        self.router_cache.clear()
        self.response_cache.clear()


# Global cache instance
cache_manager = CacheManager()
