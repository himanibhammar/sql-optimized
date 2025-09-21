"""
Query Caching System

This module implements an LRU cache for SQL queries with TTL (Time To Live) support.
It helps improve performance by caching frequently used queries and their results.
"""

import time
import hashlib
import json
from typing import Any, Optional, Dict
from collections import OrderedDict
import threading

class QueryCache:
    """
    LRU Cache implementation for SQL queries with TTL support.
    
    Features:
    - LRU eviction policy
    - TTL (Time To Live) for cache entries
    - Thread-safe operations
    - Cache statistics
    - Automatic cleanup of expired entries
    """
    
    def __init__(self, max_size: int = 100, default_ttl: int = 1800):
        """
        Initialize the cache.
        
        Args:
            max_size: Maximum number of entries in the cache
            default_ttl: Default TTL in seconds (30 minutes)
        """
        self.max_size = max_size
        self.default_ttl = default_ttl
        self.cache: OrderedDict[str, Dict[str, Any]] = OrderedDict()
        self.lock = threading.RLock()
        self.stats = {
            'hits': 0,
            'misses': 0,
            'evictions': 0,
            'expired': 0
        }
    
    def _generate_key(self, query: str, schema_hash: str = "") -> str:
        """
        Generate a cache key from query and schema.
        
        Args:
            query: SQL query string
            schema_hash: Hash of the database schema
            
        Returns:
            Cache key string
        """
        key_data = f"{query}:{schema_hash}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def _is_expired(self, entry: Dict[str, Any]) -> bool:
        """Check if a cache entry has expired."""
        return time.time() > entry['expires_at']
    
    def _cleanup_expired(self):
        """Remove expired entries from the cache."""
        current_time = time.time()
        expired_keys = []
        
        for key, entry in self.cache.items():
            if current_time > entry['expires_at']:
                expired_keys.append(key)
        
        for key in expired_keys:
            del self.cache[key]
            self.stats['expired'] += 1
    
    def get(self, query: str, schema_hash: str = "") -> Optional[Any]:
        """
        Get a value from the cache.
        
        Args:
            query: SQL query string
            schema_hash: Hash of the database schema
            
        Returns:
            Cached value or None if not found/expired
        """
        with self.lock:
            key = self._generate_key(query, schema_hash)
            
            if key not in self.cache:
                self.stats['misses'] += 1
                return None
            
            entry = self.cache[key]
            
            # Check if expired
            if self._is_expired(entry):
                del self.cache[key]
                self.stats['expired'] += 1
                self.stats['misses'] += 1
                return None
            
            # Move to end (most recently used)
            self.cache.move_to_end(key)
            self.stats['hits'] += 1
            return entry['value']
    
    def put(self, query: str, value: Any, schema_hash: str = "", ttl: Optional[int] = None) -> None:
        """
        Put a value in the cache.
        
        Args:
            query: SQL query string
            value: Value to cache
            schema_hash: Hash of the database schema
            ttl: TTL in seconds (uses default if None)
        """
        with self.lock:
            key = self._generate_key(query, schema_hash)
            ttl = ttl or self.default_ttl
            
            # Clean up expired entries first
            self._cleanup_expired()
            
            # Remove existing entry if it exists
            if key in self.cache:
                del self.cache[key]
            
            # Add new entry
            self.cache[key] = {
                'value': value,
                'expires_at': time.time() + ttl,
                'created_at': time.time()
            }
            
            # Evict LRU entries if over capacity
            while len(self.cache) > self.max_size:
                # Remove least recently used (first item)
                oldest_key = next(iter(self.cache))
                del self.cache[oldest_key]
                self.stats['evictions'] += 1
    
    def delete(self, query: str, schema_hash: str = "") -> bool:
        """
        Delete a value from the cache.
        
        Args:
            query: SQL query string
            schema_hash: Hash of the database schema
            
        Returns:
            True if deleted, False if not found
        """
        with self.lock:
            key = self._generate_key(query, schema_hash)
            if key in self.cache:
                del self.cache[key]
                return True
            return False
    
    def clear(self) -> None:
        """Clear all entries from the cache."""
        with self.lock:
            self.cache.clear()
            self.stats = {
                'hits': 0,
                'misses': 0,
                'evictions': 0,
                'expired': 0
            }
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics.
        
        Returns:
            Dictionary with cache statistics
        """
        with self.lock:
            total_requests = self.stats['hits'] + self.stats['misses']
            hit_rate = (self.stats['hits'] / total_requests * 100) if total_requests > 0 else 0
            
            return {
                'size': len(self.cache),
                'max_size': self.max_size,
                'hits': self.stats['hits'],
                'misses': self.stats['misses'],
                'hit_rate': round(hit_rate, 2),
                'evictions': self.stats['evictions'],
                'expired': self.stats['expired']
            }
    
    def get_entries(self) -> Dict[str, Dict[str, Any]]:
        """
        Get all cache entries (for debugging).
        
        Returns:
            Dictionary of cache entries
        """
        with self.lock:
            return dict(self.cache)

# Global cache instance
query_cache = QueryCache(max_size=100, default_ttl=1800)  # 30 minutes TTL
