from typing import Optional
import json
import time
from pathlib import Path

class CacheManager:
    def __init__(self, cache_file: str = "cache.json"):
        self.cache = {}
        self.cache_duration = 3600  # 1 hour
        self.cache_file = cache_file

    def get_cached_response(self, query: str) -> Optional[str]:
        """Get cached response if available and not expired"""
        current_time = time.time()
        if query in self.cache:
            cached_item = self.cache[query]
            if current_time - cached_item["timestamp"] < self.cache_duration:
                return cached_item["response"]
            else:
                del self.cache[query]
        return None

    def cache_response(self, query: str, response: str):
        """Cache a new response"""
        self.cache[query] = {
            "response": response,
            "timestamp": time.time()
        }
        self._save_cache()

    def _save_cache(self):
        """Save cache to file"""
        try:
            with open(self.cache_file, 'w') as f:
                json.dump(self.cache, f)
        except Exception as e:
            print(f"Error saving cache: {str(e)}")

    def _load_cache(self):
        """Load cache from file"""
        try:
            if Path(self.cache_file).exists():
                with open(self.cache_file, 'r') as f:
                    self.cache = json.load(f)
        except Exception as e:
            print(f"Error loading cache: {str(e)}")
