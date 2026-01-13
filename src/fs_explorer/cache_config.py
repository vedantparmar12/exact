"""
Configuration for the multi-tier caching system.

This module defines the cache configuration dataclass and loads settings
from environment variables with sensible defaults.
"""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

# Load environment variables
_env_path = Path(__file__).parent.parent.parent / ".env"
if _env_path.exists():
    load_dotenv(_env_path)


@dataclass
class CacheConfig:
    """Configuration for the multi-tier caching system."""

    # Global cache settings
    enabled: bool = True
    ttl_seconds: int = 86400  # 24 hours

    # L1 Cache (In-Memory LRU)
    l1_max_entries: int = 100
    l1_max_size_mb: int = 200

    # L2 Cache (SQLite Persistent)
    l2_max_entries: int = 10000
    l2_max_size_mb: int = 1024

    # L3 Cache (Semantic Similarity)
    l3_enabled: bool = True
    l3_similarity_threshold: float = 0.85

    # Database
    cache_db_path: str = ".cache/cache.db"

    # Session Management
    session_cleanup_days: int = 30


def load_cache_config() -> CacheConfig:
    """
    Load cache configuration from environment variables.

    Returns:
        CacheConfig with settings from environment or defaults
    """
    return CacheConfig(
        enabled=os.getenv("CACHE_ENABLED", "true").lower() == "true",
        ttl_seconds=int(os.getenv("CACHE_TTL_SECONDS", "86400")),
        l1_max_entries=int(os.getenv("L1_MAX_ENTRIES", "100")),
        l1_max_size_mb=int(os.getenv("L1_MAX_SIZE_MB", "200")),
        l2_max_entries=int(os.getenv("L2_MAX_ENTRIES", "10000")),
        l2_max_size_mb=int(os.getenv("L2_MAX_SIZE_MB", "1024")),
        l3_enabled=os.getenv("L3_ENABLED", "true").lower() == "true",
        l3_similarity_threshold=float(os.getenv("L3_SIMILARITY_THRESHOLD", "0.85")),
        cache_db_path=os.getenv("CACHE_DB_PATH", ".cache/cache.db"),
        session_cleanup_days=int(os.getenv("SESSION_CLEANUP_DAYS", "30")),
    )
