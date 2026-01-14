"""
Session management for tracking user query history.

This module provides session tracking and query history storage,
allowing users to view past queries and resume sessions.
"""

import json
import logging
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

import aiosqlite

logger = logging.getLogger(__name__)


@dataclass
class Session:
    """User session metadata."""

    session_id: str
    created_at: float
    last_accessed: float
    metadata: dict[str, Any]


@dataclass
class QueryRecord:
    """Record of a single query in session history."""

    original_query: str
    decomposed_queries: list[str]
    cache_hit: bool
    cache_level: Optional[str]  # 'l1', 'l2', 'l3', or None
    result: dict[str, Any]
    timestamp: float
    tokens_used: int
    tokens_saved: int


class SessionManager:
    """
    Manages user sessions and query history.

    Stores session metadata and query history in SQLite, allowing
    users to retrieve past queries and track their usage.
    """

    def __init__(self, db_path: str):
        """
        Initialize session manager.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path

    async def initialize(self) -> None:
        """Initialize database schema."""
        # Ensure directory exists
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

        async with aiosqlite.connect(self.db_path) as db:
            # Sessions table
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    created_at REAL NOT NULL,
                    last_accessed REAL NOT NULL,
                    metadata_json TEXT
                )
            """
            )

            # Query history table
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS query_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    original_query TEXT NOT NULL,
                    decomposed_queries_json TEXT NOT NULL,
                    cache_hit INTEGER NOT NULL,
                    cache_level TEXT,
                    result_json TEXT NOT NULL,
                    timestamp REAL NOT NULL,
                    tokens_used INTEGER DEFAULT 0,
                    tokens_saved INTEGER DEFAULT 0,
                    FOREIGN KEY (session_id) REFERENCES sessions(session_id)
                )
            """
            )

            # Create indexes
            await db.execute(
                "CREATE INDEX IF NOT EXISTS idx_session_id ON query_history(session_id)"
            )
            await db.execute(
                "CREATE INDEX IF NOT EXISTS idx_timestamp ON query_history(timestamp)"
            )

            await db.commit()

        logger.info("Session manager initialized")

    async def create_session(self, metadata: Optional[dict[str, Any]] = None) -> str:
        """
        Create a new session.

        Args:
            metadata: Optional metadata to store with session

        Returns:
            Session ID (UUID)
        """
        session_id = str(uuid.uuid4())
        current_time = time.time()

        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                INSERT INTO sessions (session_id, created_at, last_accessed, metadata_json)
                VALUES (?, ?, ?, ?)
            """,
                (
                    session_id,
                    current_time,
                    current_time,
                    json.dumps(metadata or {}),
                ),
            )
            await db.commit()

        logger.info(f"Created session: {session_id}")
        return session_id

    async def get_session(self, session_id: str) -> Optional[Session]:
        """
        Get session metadata.

        Args:
            session_id: Session ID

        Returns:
            Session object if found, None otherwise
        """
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """
                SELECT session_id, created_at, last_accessed, metadata_json
                FROM sessions
                WHERE session_id = ?
            """,
                (session_id,),
            )

            row = await cursor.fetchone()

            if not row:
                return None

            session_id, created_at, last_accessed, metadata_json = row

            return Session(
                session_id=session_id,
                created_at=created_at,
                last_accessed=last_accessed,
                metadata=json.loads(metadata_json) if metadata_json else {},
            )

    async def update_session_access(self, session_id: str) -> None:
        """
        Update session last accessed time.

        Args:
            session_id: Session ID
        """
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                UPDATE sessions
                SET last_accessed = ?
                WHERE session_id = ?
            """,
                (time.time(), session_id),
            )
            await db.commit()

    async def record_query(
        self, session_id: str, query_record: QueryRecord
    ) -> None:
        """
        Record a query in session history.

        Args:
            session_id: Session ID
            query_record: Query record to store
        """
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                INSERT INTO query_history (
                    session_id, original_query, decomposed_queries_json,
                    cache_hit, cache_level, result_json, timestamp,
                    tokens_used, tokens_saved
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    session_id,
                    query_record.original_query,
                    json.dumps(query_record.decomposed_queries),
                    1 if query_record.cache_hit else 0,
                    query_record.cache_level,
                    json.dumps(query_record.result),
                    query_record.timestamp,
                    query_record.tokens_used,
                    query_record.tokens_saved,
                ),
            )
            await db.commit()

        # Update session access time
        await self.update_session_access(session_id)

    async def get_history(
        self, session_id: str, limit: int = 50
    ) -> list[QueryRecord]:
        """
        Get query history for a session.

        Args:
            session_id: Session ID
            limit: Maximum number of records to return (default: 50)

        Returns:
            List of query records, most recent first
        """
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """
                SELECT original_query, decomposed_queries_json, cache_hit,
                       cache_level, result_json, timestamp, tokens_used, tokens_saved
                FROM query_history
                WHERE session_id = ?
                ORDER BY timestamp DESC
                LIMIT ?
            """,
                (session_id, limit),
            )

            records = []
            async for row in cursor:
                (
                    original_query,
                    decomposed_queries_json,
                    cache_hit,
                    cache_level,
                    result_json,
                    timestamp,
                    tokens_used,
                    tokens_saved,
                ) = row

                records.append(
                    QueryRecord(
                        original_query=original_query,
                        decomposed_queries=json.loads(decomposed_queries_json),
                        cache_hit=bool(cache_hit),
                        cache_level=cache_level,
                        result=json.loads(result_json),
                        timestamp=timestamp,
                        tokens_used=tokens_used,
                        tokens_saved=tokens_saved,
                    )
                )

            return records

    async def cleanup_old_sessions(self, days: int = 30) -> int:
        """
        Remove sessions and history older than specified days.

        Args:
            days: Number of days to keep (default: 30)

        Returns:
            Number of sessions removed
        """
        cutoff_time = time.time() - (days * 24 * 3600)

        async with aiosqlite.connect(self.db_path) as db:
            # Delete old query history first (foreign key constraint)
            await db.execute(
                """
                DELETE FROM query_history
                WHERE session_id IN (
                    SELECT session_id FROM sessions
                    WHERE last_accessed < ?
                )
            """,
                (cutoff_time,),
            )

            # Delete old sessions
            cursor = await db.execute(
                "DELETE FROM sessions WHERE last_accessed < ?", (cutoff_time,)
            )

            await db.commit()
            return cursor.rowcount

    async def get_session_stats(self, session_id: str) -> dict[str, Any]:
        """
        Get statistics for a session.

        Args:
            session_id: Session ID

        Returns:
            Dictionary with session statistics
        """
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """
                SELECT
                    COUNT(*) as total_queries,
                    SUM(CASE WHEN cache_hit = 1 THEN 1 ELSE 0 END) as cache_hits,
                    SUM(tokens_used) as total_tokens_used,
                    SUM(tokens_saved) as total_tokens_saved
                FROM query_history
                WHERE session_id = ?
            """,
                (session_id,),
            )

            row = await cursor.fetchone()

            if not row:
                return {
                    "total_queries": 0,
                    "cache_hits": 0,
                    "cache_hit_rate": 0.0,
                    "total_tokens_used": 0,
                    "total_tokens_saved": 0,
                }

            total_queries, cache_hits, total_tokens_used, total_tokens_saved = row

            return {
                "total_queries": total_queries or 0,
                "cache_hits": cache_hits or 0,
                "cache_hit_rate": (cache_hits / total_queries) if total_queries else 0.0,
                "total_tokens_used": total_tokens_used or 0,
                "total_tokens_saved": total_tokens_saved or 0,
            }
