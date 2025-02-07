from typing import Optional
import json
import time
from pathlib import Path
import gc

class CacheManager:
    def __init__(self, cache_file: str = "cache.json", max_cache_size: int = 1000):
        self.cache = {}
        self.cache_duration = 3600  # 1 hour
        self.cache_file = cache_file
        self.max_cache_size = max_cache_size
        self._load_cache()

    def get_cached_response(self, query: str) -> Optional[str]:
        """Get cached response if available and not expired"""
        try:
            current_time = time.time()
            if query in self.cache:
                cached_item = self.cache[query]
                if current_time - cached_item["timestamp"] < self.cache_duration:
                    return cached_item["response"]
                else:
                    # Remove expired cache entry
                    del self.cache[query]
                    gc.collect()  # Clean up memory
            return None
        except Exception as e:
            print(f"Error retrieving from cache: {str(e)}")
            return None

    def cache_response(self, query: str, response: str):
        """Cache a new response with size management"""
        try:
            # Remove oldest entries if cache is too large
            if len(self.cache) >= self.max_cache_size:
                # Sort by timestamp and remove oldest entries
                oldest_queries = sorted(
                    self.cache.items(),
                    key=lambda x: x[1]["timestamp"]
                )[:len(self.cache) - self.max_cache_size + 1]

                for old_query, _ in oldest_queries:
                    del self.cache[old_query]
                gc.collect()  # Clean up memory

            # Add new cache entry
            self.cache[query] = {
                "response": response,
                "timestamp": time.time()
            }
            self._save_cache()
        except Exception as e:
            print(f"Error caching response: {str(e)}")

    def _save_cache(self):
        """Save cache to file with error handling"""
        try:
            with open(self.cache_file, 'w') as f:
                json.dump(self.cache, f)
        except Exception as e:
            print(f"Error saving cache: {str(e)}")

    def _load_cache(self):
        """Load cache from file with validation"""
        try:
            if Path(self.cache_file).exists():
                with open(self.cache_file, 'r') as f:
                    loaded_cache = json.load(f)
                    # Validate and clean expired entries
                    current_time = time.time()
                    self.cache = {
                        k: v for k, v in loaded_cache.items()
                        if current_time - v["timestamp"] < self.cache_duration
                    }
                    gc.collect()  # Clean up memory
        except Exception as e:
            print(f"Error loading cache: {str(e)}")
            self.cache = {}  # Reset cache on error

    def clear_expired_cache(self):
        """Manually clear expired cache entries"""
        try:
            current_time = time.time()
            expired_keys = [
                k for k, v in self.cache.items()
                if current_time - v["timestamp"] >= self.cache_duration
            ]

            for k in expired_keys:
                del self.cache[k]

            if expired_keys:
                self._save_cache()
                gc.collect()
        except Exception as e:
            print(f"Error clearing expired cache: {str(e)}")