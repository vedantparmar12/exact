"""
Data models for the caching system.

This module defines the core data structures used for caching query results,
including cache keys, entries, and statistics.
"""

import hashlib
import time
from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class CacheKey:
    """
    Cache key for a query result.

    Combines the query text, folder path, and folder hash to create a unique
    identifier for a cached result.
    """

    query_text: str
    folder_path: str
    folder_hash: str

    def to_string(self) -> str:
        """Convert cache key to a string identifier."""
        combined = f"{self.query_text}|{self.folder_path}|{self.folder_hash}"
        return hashlib.sha256(combined.encode()).hexdigest()

    def __hash__(self) -> int:
        return hash(self.to_string())

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, CacheKey):
            return False
        return self.to_string() == other.to_string()


@dataclass
class CacheEntry:
    """
    A cached query result with metadata.

    Stores the result data, timing information, token usage, and optional
    embedding for semantic similarity matching.
    """

    cache_key: CacheKey
    result: dict[str, Any]
    tokens_saved: int
    created_at: float = field(default_factory=time.time)
    last_accessed: float = field(default_factory=time.time)
    ttl_seconds: int = 86400  # 24 hours default
    embedding: Optional[bytes] = None  # Serialized numpy array
    access_count: int = 1

    def is_expired(self) -> bool:
        """Check if this cache entry has expired based on TTL."""
        age_seconds = time.time() - self.created_at
        return age_seconds > self.ttl_seconds

    def age_seconds(self) -> float:
        """Get the age of this cache entry in seconds."""
        return time.time() - self.created_at

    def update_access(self) -> None:
        """Update last accessed time and increment access count."""
        self.last_accessed = time.time()
        self.access_count += 1


@dataclass
class CacheStats:
    """
    Statistics for a cache level.
    """

    hits: int = 0
    misses: int = 0
    entries: int = 0
    size_mb: float = 0.0
    avg_latency_ms: float = 0.0

    @property
    def hit_rate(self) -> float:
        """Calculate hit rate (0.0 to 1.0)."""
        total = self.hits + self.misses
        if total == 0:
            return 0.0
        return self.hits / total


@dataclass
class OverallCacheStats:
    """
    Aggregate statistics across all cache levels.
    """

    l1: CacheStats
    l2: CacheStats
    l3: CacheStats
    total_tokens_saved: int = 0
    total_cost_saved: float = 0.0

    @property
    def hit_rate(self) -> float:
        """Calculate overall hit rate."""
        total_hits = self.l1.hits + self.l2.hits + self.l3.hits
        total_misses = self.l1.misses + self.l2.misses + self.l3.misses
        total = total_hits + total_misses
        if total == 0:
            return 0.0
        return total_hits / total

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "l1": {
                "hits": self.l1.hits,
                "misses": self.l1.misses,
                "entries": self.l1.entries,
                "size_mb": round(self.l1.size_mb, 2),
                "hit_rate": round(self.l1.hit_rate, 3),
            },
            "l2": {
                "hits": self.l2.hits,
                "misses": self.l2.misses,
                "entries": self.l2.entries,
                "size_mb": round(self.l2.size_mb, 2),
                "hit_rate": round(self.l2.hit_rate, 3),
            },
            "l3": {
                "hits": self.l3.hits,
                "misses": self.l3.misses,
                "entries": self.l3.entries,
                "hit_rate": round(self.l3.hit_rate, 3),
            },
            "overall": {
                "hit_rate": round(self.hit_rate, 3),
                "total_tokens_saved": self.total_tokens_saved,
                "total_cost_saved": round(self.total_cost_saved, 6),
            },
        }
