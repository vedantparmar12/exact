"""
Multi-tier caching system for query results.

This module implements a three-tier cache hierarchy:
- L1: In-memory LRU cache (fastest, volatile)
- L2: SQLite persistent cache (fast, survives restarts)
- L3: Semantic similarity search (slowest, finds similar queries)
"""

import hashlib
import json
import logging
import sys
import time
from collections import OrderedDict
from pathlib import Path
from typing import Optional

import aiosqlite
import numpy as np

from .cache_config import CacheConfig
from .cache_models import CacheEntry, CacheKey, CacheStats, OverallCacheStats
from .embeddings import EmbeddingService
from .fs import SUPPORTED_EXTENSIONS

logger = logging.getLogger(__name__)


# =============================================================================
# Folder Hash Computation
# =============================================================================


def compute_folder_hash(folder_path: str) -> str:
    """
    Compute hash of folder structure and file modification times.

    This hash is used to detect when files in the folder have been modified,
    allowing automatic cache invalidation.

    Args:
        folder_path: Path to the folder

    Returns:
        SHA256 hash (truncated to 16 characters)
    """
    hash_input = []
    folder = Path(folder_path).resolve()

    if not folder.exists() or not folder.is_dir():
        return ""

    # Include all files with supported extensions
    for file_path in sorted(folder.rglob("*")):
        if file_path.is_file() and file_path.suffix.lower() in SUPPORTED_EXTENSIONS:
            try:
                relative_path = file_path.relative_to(folder)
                mtime = file_path.stat().st_mtime
                hash_input.append(f"{relative_path}:{mtime}")
            except (OSError, ValueError):
                continue

    # Hash the concatenated string
    hash_str = "|".join(hash_input)
    return hashlib.sha256(hash_str.encode()).hexdigest()[:16]


# =============================================================================
# L1 Cache (In-Memory LRU)
# =============================================================================


class L1Cache:
    """
    In-memory LRU cache for fastest access.

    Uses OrderedDict for O(1) LRU operations with automatic eviction
    when size or entry limits are exceeded.
    """

    def __init__(self, config: CacheConfig):
        """
        Initialize L1 cache.

        Args:
            config: Cache configuration
        """
        self.config = config
        self.cache: OrderedDict[str, CacheEntry] = OrderedDict()
        self.max_size_bytes = config.l1_max_size_mb * 1024 * 1024
        self.max_entries = config.l1_max_entries
        self.current_size_bytes = 0

        # Statistics
        self.hits = 0
        self.misses = 0

    async def get(self, key: CacheKey) -> Optional[CacheEntry]:
        """
        Get entry from cache.

        Args:
            key: Cache key

        Returns:
            Cache entry if found and not expired, None otherwise
        """
        key_str = key.to_string()

        if key_str not in self.cache:
            self.misses += 1
            return None

        entry = self.cache[key_str]

        # Check TTL
        if entry.is_expired():
            del self.cache[key_str]
            self.misses += 1
            return None

        # Move to end (mark as recently used)
        self.cache.move_to_end(key_str)

        # Update access time
        entry.update_access()

        self.hits += 1
        return entry

    async def put(self, entry: CacheEntry) -> None:
        """
        Store entry in cache.

        Args:
            entry: Cache entry to store
        """
        key_str = entry.cache_key.to_string()
        entry_size = self._estimate_entry_size(entry)

        # Remove existing entry if updating
        if key_str in self.cache:
            old_entry = self.cache[key_str]
            self.current_size_bytes -= self._estimate_entry_size(old_entry)
            del self.cache[key_str]

        # Evict entries until we have space
        while (
            self.current_size_bytes + entry_size > self.max_size_bytes
            or len(self.cache) >= self.max_entries
        ) and self.cache:
            # Remove least recently used (first item)
            oldest_key, oldest_entry = self.cache.popitem(last=False)
            self.current_size_bytes -= self._estimate_entry_size(oldest_entry)

        # Add new entry
        self.cache[key_str] = entry
        self.current_size_bytes += entry_size

    async def invalidate(
        self, folder: Optional[str] = None, query: Optional[str] = None
    ) -> int:
        """
        Invalidate cache entries.

        Args:
            folder: If specified, only invalidate entries for this folder
            query: If specified, only invalidate entries matching this query

        Returns:
            Number of entries invalidated
        """
        keys_to_remove = []

        for key_str, entry in self.cache.items():
            should_remove = True

            if folder and entry.cache_key.folder_path != folder:
                should_remove = False

            if query and entry.cache_key.query_text != query:
                should_remove = False

            if should_remove:
                keys_to_remove.append(key_str)

        # Remove entries
        for key_str in keys_to_remove:
            entry = self.cache[key_str]
            self.current_size_bytes -= self._estimate_entry_size(entry)
            del self.cache[key_str]

        return len(keys_to_remove)

    async def get_stats(self) -> CacheStats:
        """Get cache statistics."""
        return CacheStats(
            hits=self.hits,
            misses=self.misses,
            entries=len(self.cache),
            size_mb=self.current_size_bytes / (1024 * 1024),
        )

    def _estimate_entry_size(self, entry: CacheEntry) -> int:
        """Estimate size of cache entry in bytes."""
        return sys.getsizeof(entry.result) + sys.getsizeof(entry.cache_key)


# =============================================================================
# L2 Cache (SQLite Persistent)
# =============================================================================


class L2Cache:
    """
    SQLite-based persistent cache for surviving restarts.

    Stores cache entries in a SQLite database with automatic TTL expiration
    and size-based eviction.
    """

    def __init__(self, db_path: str, config: CacheConfig):
        """
        Initialize L2 cache.

        Args:
            db_path: Path to SQLite database file
            config: Cache configuration
        """
        self.db_path = db_path
        self.config = config

        # Statistics
        self.hits = 0
        self.misses = 0

    async def initialize(self) -> None:
        """Initialize database schema."""
        # Ensure directory exists
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS cache_entries (
                    cache_key TEXT PRIMARY KEY,
                    query_text TEXT NOT NULL,
                    folder_path TEXT NOT NULL,
                    folder_hash TEXT NOT NULL,
                    result_json TEXT NOT NULL,
                    embedding BLOB,
                    created_at REAL NOT NULL,
                    last_accessed REAL NOT NULL,
                    access_count INTEGER DEFAULT 1,
                    tokens_saved INTEGER DEFAULT 0,
                    ttl_seconds INTEGER DEFAULT 86400
                )
            """
            )

            # Create indexes
            await db.execute(
                "CREATE INDEX IF NOT EXISTS idx_folder_path ON cache_entries(folder_path)"
            )
            await db.execute(
                "CREATE INDEX IF NOT EXISTS idx_created_at ON cache_entries(created_at)"
            )
            await db.execute(
                "CREATE INDEX IF NOT EXISTS idx_query_text ON cache_entries(query_text)"
            )

            await db.commit()

    async def get(self, key: CacheKey) -> Optional[CacheEntry]:
        """
        Get entry from cache.

        Args:
            key: Cache key

        Returns:
            Cache entry if found and not expired, None otherwise
        """
        key_str = key.to_string()

        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """
                SELECT query_text, folder_path, folder_hash, result_json,
                       embedding, created_at, last_accessed, access_count,
                       tokens_saved, ttl_seconds
                FROM cache_entries
                WHERE cache_key = ?
            """,
                (key_str,),
            )

            row = await cursor.fetchone()

            if not row:
                self.misses += 1
                return None

            # Parse row
            (
                query_text,
                folder_path,
                folder_hash,
                result_json,
                embedding,
                created_at,
                last_accessed,
                access_count,
                tokens_saved,
                ttl_seconds,
            ) = row

            # Check TTL
            age_seconds = time.time() - created_at
            if age_seconds > ttl_seconds:
                # Expired, delete it
                await db.execute("DELETE FROM cache_entries WHERE cache_key = ?", (key_str,))
                await db.commit()
                self.misses += 1
                return None

            # Create cache entry
            entry = CacheEntry(
                cache_key=CacheKey(query_text, folder_path, folder_hash),
                result=json.loads(result_json),
                tokens_saved=tokens_saved,
                created_at=created_at,
                last_accessed=last_accessed,
                ttl_seconds=ttl_seconds,
                embedding=embedding,
                access_count=access_count,
            )

            # Update access time
            await db.execute(
                """
                UPDATE cache_entries
                SET last_accessed = ?, access_count = access_count + 1
                WHERE cache_key = ?
            """,
                (time.time(), key_str),
            )
            await db.commit()

            self.hits += 1
            return entry

    async def put(self, entry: CacheEntry) -> None:
        """
        Store entry in cache.

        Args:
            entry: Cache entry to store
        """
        key_str = entry.cache_key.to_string()

        async with aiosqlite.connect(self.db_path) as db:
            # Insert or replace
            await db.execute(
                """
                INSERT OR REPLACE INTO cache_entries (
                    cache_key, query_text, folder_path, folder_hash,
                    result_json, embedding, created_at, last_accessed,
                    access_count, tokens_saved, ttl_seconds
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    key_str,
                    entry.cache_key.query_text,
                    entry.cache_key.folder_path,
                    entry.cache_key.folder_hash,
                    json.dumps(entry.result),
                    entry.embedding,
                    entry.created_at,
                    entry.last_accessed,
                    entry.access_count,
                    entry.tokens_saved,
                    entry.ttl_seconds,
                ),
            )

            await db.commit()

        # Enforce size limits
        await self._enforce_size_limits()

    async def invalidate(
        self, folder: Optional[str] = None, query: Optional[str] = None
    ) -> int:
        """
        Invalidate cache entries.

        Args:
            folder: If specified, only invalidate entries for this folder
            query: If specified, only invalidate entries matching this query

        Returns:
            Number of entries invalidated
        """
        async with aiosqlite.connect(self.db_path) as db:
            if folder and query:
                cursor = await db.execute(
                    "DELETE FROM cache_entries WHERE folder_path = ? AND query_text = ?",
                    (folder, query),
                )
            elif folder:
                cursor = await db.execute(
                    "DELETE FROM cache_entries WHERE folder_path = ?", (folder,)
                )
            elif query:
                cursor = await db.execute(
                    "DELETE FROM cache_entries WHERE query_text = ?", (query,)
                )
            else:
                cursor = await db.execute("DELETE FROM cache_entries")

            await db.commit()
            return cursor.rowcount

    async def cleanup_expired(self) -> int:
        """
        Remove expired entries based on TTL.

        Returns:
            Number of entries removed
        """
        current_time = time.time()

        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """
                DELETE FROM cache_entries
                WHERE (? - created_at) > ttl_seconds
            """,
                (current_time,),
            )
            await db.commit()
            return cursor.rowcount

    async def get_stats(self) -> CacheStats:
        """Get cache statistics."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("SELECT COUNT(*) FROM cache_entries")
            row = await cursor.fetchone()
            entries = row[0] if row else 0

            # Estimate size (rough approximation)
            try:
                db_file_size = Path(self.db_path).stat().st_size
                size_mb = db_file_size / (1024 * 1024)
            except (OSError, FileNotFoundError):
                size_mb = 0.0

        return CacheStats(
            hits=self.hits, misses=self.misses, entries=entries, size_mb=size_mb
        )

    async def _enforce_size_limits(self) -> None:
        """Enforce max entries limit using LRU eviction."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("SELECT COUNT(*) FROM cache_entries")
            row = await cursor.fetchone()
            count = row[0] if row else 0

            if count > self.config.l2_max_entries:
                # Remove oldest entries
                to_remove = count - self.config.l2_max_entries
                await db.execute(
                    """
                    DELETE FROM cache_entries
                    WHERE cache_key IN (
                        SELECT cache_key FROM cache_entries
                        ORDER BY last_accessed ASC
                        LIMIT ?
                    )
                """,
                    (to_remove,),
                )
                await db.commit()


# =============================================================================
# L3 Cache (Semantic Similarity)
# =============================================================================


class L3Cache:
    """
    Semantic similarity-based cache using embeddings.

    Finds similar queries using embedding vectors and cosine similarity,
    allowing cache hits for queries that are semantically similar but not identical.
    """

    def __init__(
        self, l2_cache: L2Cache, embedding_service: EmbeddingService, config: CacheConfig
    ):
        """
        Initialize L3 cache.

        Args:
            l2_cache: L2 cache instance to search
            embedding_service: Service for generating embeddings
            config: Cache configuration
        """
        self.l2_cache = l2_cache
        self.embedding_service = embedding_service
        self.config = config

        # Statistics
        self.hits = 0
        self.misses = 0

    async def get(
        self, query: str, folder: str
    ) -> Optional[tuple[CacheEntry, float]]:
        """
        Find most similar cached query.

        Args:
            query: Query text
            folder: Folder path

        Returns:
            Tuple of (cache entry, similarity score) if match found, None otherwise
        """
        if not self.config.l3_enabled:
            self.misses += 1
            return None

        try:
            # Generate embedding for query
            query_embedding = await self.embedding_service.get_embedding(query)

            # Search L2 cache for similar queries in same folder
            async with aiosqlite.connect(self.l2_cache.db_path) as db:
                cursor = await db.execute(
                    """
                    SELECT cache_key, query_text, folder_path, folder_hash,
                           result_json, embedding, created_at, last_accessed,
                           access_count, tokens_saved, ttl_seconds
                    FROM cache_entries
                    WHERE folder_path = ? AND embedding IS NOT NULL
                """,
                    (folder,),
                )

                best_match = None
                best_similarity = self.config.l3_similarity_threshold

                async for row in cursor:
                    (
                        cache_key,
                        query_text,
                        folder_path,
                        folder_hash,
                        result_json,
                        embedding_blob,
                        created_at,
                        last_accessed,
                        access_count,
                        tokens_saved,
                        ttl_seconds,
                    ) = row

                    # Check TTL
                    age_seconds = time.time() - created_at
                    if age_seconds > ttl_seconds:
                        continue

                    # Deserialize embedding
                    cached_embedding = self.embedding_service.deserialize_embedding(
                        embedding_blob
                    )

                    # Compute similarity
                    similarity = self.embedding_service.compute_similarity(
                        query_embedding, cached_embedding
                    )

                    # Keep best match
                    if similarity > best_similarity:
                        best_similarity = similarity
                        best_match = (
                            query_text,
                            folder_path,
                            folder_hash,
                            result_json,
                            created_at,
                            last_accessed,
                            access_count,
                            tokens_saved,
                            ttl_seconds,
                            embedding_blob,
                        )

            if best_match:
                (
                    query_text,
                    folder_path,
                    folder_hash,
                    result_json,
                    created_at,
                    last_accessed,
                    access_count,
                    tokens_saved,
                    ttl_seconds,
                    embedding_blob,
                ) = best_match

                entry = CacheEntry(
                    cache_key=CacheKey(query_text, folder_path, folder_hash),
                    result=json.loads(result_json),
                    tokens_saved=tokens_saved,
                    created_at=created_at,
                    last_accessed=last_accessed,
                    ttl_seconds=ttl_seconds,
                    embedding=embedding_blob,
                    access_count=access_count,
                )

                self.hits += 1
                logger.info(
                    f"L3 cache hit: '{query}' matched '{query_text}' (similarity={best_similarity:.3f})"
                )
                return (entry, best_similarity)

            self.misses += 1
            return None

        except Exception as e:
            logger.error(f"L3 cache error: {e}")
            self.misses += 1
            return None

    async def get_stats(self) -> CacheStats:
        """Get cache statistics."""
        return CacheStats(hits=self.hits, misses=self.misses, entries=0)


# =============================================================================
# Multi-Tier Cache Orchestrator
# =============================================================================


class MultiTierCache:
    """
    Orchestrates the three-tier cache hierarchy.

    Checks L1 → L2 → L3 in order, promoting hits to faster tiers.
    Stores new entries in both L1 and L2 with embeddings for L3.
    """

    def __init__(self, config: CacheConfig, db_path: str):
        """
        Initialize multi-tier cache.

        Args:
            config: Cache configuration
            db_path: Path to SQLite database
        """
        self.config = config

        # Initialize cache layers
        self.l1_cache = L1Cache(config)
        self.l2_cache = L2Cache(db_path, config)
        self.embedding_service = EmbeddingService()
        self.l3_cache = L3Cache(self.l2_cache, self.embedding_service, config)

    async def initialize(self) -> None:
        """Initialize cache system."""
        await self.l2_cache.initialize()
        logger.info("Multi-tier cache system initialized")

    async def get(
        self, query: str, folder: str
    ) -> Optional[tuple[CacheEntry, str]]:
        """
        Get cached result, checking all tiers.

        Args:
            query: Query text (decomposed sub-query)
            folder: Folder path

        Returns:
            Tuple of (cache entry, level) where level is 'l1', 'l2', or 'l3'
            Returns None if not found in any tier
        """
        if not self.config.enabled:
            return None

        # Compute folder hash
        folder_hash = compute_folder_hash(folder)
        cache_key = CacheKey(query, folder, folder_hash)

        # Check L1 (in-memory)
        entry = await self.l1_cache.get(cache_key)
        if entry:
            logger.debug(f"L1 cache hit for query: {query}")
            return (entry, "l1")

        # Check L2 (SQLite)
        entry = await self.l2_cache.get(cache_key)
        if entry:
            logger.debug(f"L2 cache hit for query: {query}")
            # Promote to L1
            await self.l1_cache.put(entry)
            return (entry, "l2")

        # Check L3 (semantic similarity)
        result = await self.l3_cache.get(query, folder)
        if result:
            entry, similarity = result
            logger.info(f"L3 cache hit for query: {query} (similarity={similarity:.3f})")
            # Promote to L1 and L2
            await self.l1_cache.put(entry)
            # Note: Don't re-put to L2 as it's already there
            return (entry, "l3")

        return None

    async def put(
        self, query: str, folder: str, result: dict, tokens_used: int
    ) -> None:
        """
        Store result in cache.

        Args:
            query: Query text (decomposed sub-query)
            folder: Folder path
            result: Result data to cache
            tokens_used: Number of tokens used (for savings calculation)
        """
        if not self.config.enabled:
            return

        # Compute folder hash
        folder_hash = compute_folder_hash(folder)
        cache_key = CacheKey(query, folder, folder_hash)

        # Generate embedding for L3
        try:
            embedding = await self.embedding_service.get_embedding(query)
            embedding_blob = self.embedding_service.serialize_embedding(embedding)
        except Exception as e:
            logger.warning(f"Failed to generate embedding: {e}")
            embedding_blob = None

        # Create cache entry
        entry = CacheEntry(
            cache_key=cache_key,
            result=result,
            tokens_saved=tokens_used,
            ttl_seconds=self.config.ttl_seconds,
            embedding=embedding_blob,
        )

        # Store in L1 and L2
        await self.l1_cache.put(entry)
        await self.l2_cache.put(entry)

        logger.debug(f"Cached result for query: {query}")

    async def invalidate(
        self, folder: Optional[str] = None, query: Optional[str] = None
    ) -> dict[str, int]:
        """
        Invalidate cache entries across all tiers.

        Args:
            folder: If specified, only invalidate entries for this folder
            query: If specified, only invalidate entries matching this query

        Returns:
            Dictionary with counts per level
        """
        l1_count = await self.l1_cache.invalidate(folder, query)
        l2_count = await self.l2_cache.invalidate(folder, query)

        logger.info(f"Invalidated {l1_count} L1 entries, {l2_count} L2 entries")

        return {"l1": l1_count, "l2": l2_count, "l3": 0}

    async def get_stats(self) -> OverallCacheStats:
        """
        Get aggregate statistics across all tiers.

        Returns:
            Overall cache statistics
        """
        l1_stats = await self.l1_cache.get_stats()
        l2_stats = await self.l2_cache.get_stats()
        l3_stats = await self.l3_cache.get_stats()

        # Calculate total tokens saved (from L2 database)
        total_tokens_saved = 0
        async with aiosqlite.connect(self.l2_cache.db_path) as db:
            cursor = await db.execute(
                "SELECT SUM(tokens_saved * access_count) FROM cache_entries"
            )
            row = await cursor.fetchone()
            if row and row[0]:
                total_tokens_saved = int(row[0])

        # Estimate cost saved (Gemini Flash pricing)
        COST_PER_MILLION_TOKENS = 0.075  # Input tokens
        total_cost_saved = (total_tokens_saved / 1_000_000) * COST_PER_MILLION_TOKENS

        return OverallCacheStats(
            l1=l1_stats,
            l2=l2_stats,
            l3=l3_stats,
            total_tokens_saved=total_tokens_saved,
            total_cost_saved=total_cost_saved,
        )
