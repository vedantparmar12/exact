"""
Embedding service for semantic similarity matching.

This module provides embedding generation using Azure OpenAI's embedding model
and cosine similarity computation for cache matching.
"""

import os
import logging
from pathlib import Path
from typing import Optional

import numpy as np
from dotenv import load_dotenv
from openai import AsyncAzureOpenAI

# Load environment variables
_env_path = Path(__file__).parent.parent.parent / ".env"
if _env_path.exists():
    load_dotenv(_env_path)

logger = logging.getLogger(__name__)


class EmbeddingService:
    """
    Service for generating embeddings and computing similarity.

    Uses Azure OpenAI's embedding model for generating vector embeddings
    and cosine similarity for matching.
    """

    def __init__(self, deployment_name: Optional[str] = None):
        """
        Initialize the embedding service.

        Args:
            deployment_name: Azure OpenAI embedding deployment name.
                           If not provided, reads from AZURE_OPENAI_EMBEDDING_DEPLOYMENT env var.
        """
        api_key = os.getenv("AZURE_OPENAI_API_KEY")
        azure_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")

        if deployment_name is None:
            deployment_name = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-ada-002")

        if api_key and azure_endpoint:
            self._client = AsyncAzureOpenAI(
                api_key=api_key,
                azure_endpoint=azure_endpoint,
                api_version="2024-08-01-preview"
            )
            self._deployment_name = deployment_name
        else:
            self._client = None
            self._deployment_name = None
            logger.warning("Azure OpenAI credentials not found. Embeddings will be disabled.")

        self._cache: dict[str, np.ndarray] = {}  # In-memory embedding cache

    async def get_embedding(self, text: str) -> np.ndarray:
        """
        Get embedding vector for text, using cache if available.

        Args:
            text: Text to generate embedding for

        Returns:
            numpy array of embedding values (typically 1536 dimensions for ada-002)

        Raises:
            ValueError: If embeddings are not configured or generation fails
        """
        if self._client is None:
            raise ValueError("Azure OpenAI embeddings not configured")

        # Check cache first
        if text in self._cache:
            logger.debug(f"Embedding cache hit for text: {text[:50]}...")
            return self._cache[text]

        try:
            # Call Azure OpenAI API for embedding
            response = await self._client.embeddings.create(
                model=self._deployment_name,
                input=text
            )

            # Extract embedding values
            if response.data and len(response.data) > 0:
                embedding = np.array(
                    response.data[0].embedding, dtype=np.float32
                )

                # Cache it for reuse
                self._cache[text] = embedding

                logger.debug(
                    f"Generated embedding for text: {text[:50]}... (dim={len(embedding)})"
                )
                return embedding
            else:
                logger.error(f"No embeddings returned for text: {text[:50]}...")
                raise ValueError("No embeddings returned from API")

        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            raise

    def compute_similarity(self, emb1: np.ndarray, emb2: np.ndarray) -> float:
        """
        Compute cosine similarity between two embeddings.

        Args:
            emb1: First embedding vector
            emb2: Second embedding vector

        Returns:
            Cosine similarity score (0.0 to 1.0, higher = more similar)
        """
        # Compute dot product
        dot_product = np.dot(emb1, emb2)

        # Compute norms
        norm1 = np.linalg.norm(emb1)
        norm2 = np.linalg.norm(emb2)

        # Avoid division by zero
        if norm1 == 0 or norm2 == 0:
            return 0.0

        # Cosine similarity
        similarity = float(dot_product / (norm1 * norm2))

        return similarity

    def serialize_embedding(self, embedding: np.ndarray) -> bytes:
        """
        Serialize numpy embedding to bytes for storage.

        Args:
            embedding: Numpy array to serialize

        Returns:
            Bytes representation
        """
        return embedding.tobytes()

    def deserialize_embedding(self, data: bytes, dtype: type = np.float32) -> np.ndarray:
        """
        Deserialize bytes back to numpy embedding.

        Args:
            data: Bytes to deserialize
            dtype: Data type of the array (default: np.float32)

        Returns:
            Numpy array
        """
        return np.frombuffer(data, dtype=dtype)

    def clear_cache(self) -> int:
        """
        Clear the in-memory embedding cache.

        Returns:
            Number of entries cleared
        """
        count = len(self._cache)
        self._cache.clear()
        logger.info(f"Cleared {count} embeddings from cache")
        return count

    def get_cache_stats(self) -> dict[str, int]:
        """
        Get statistics about the embedding cache.

        Returns:
            Dictionary with cache statistics
        """
        return {"entries": len(self._cache), "memory_mb": self._estimate_cache_size_mb()}

    def _estimate_cache_size_mb(self) -> float:
        """Estimate cache size in MB."""
        if not self._cache:
            return 0.0

        # Estimate based on embedding size
        sample_size = next(iter(self._cache.values())).nbytes
        total_size = sample_size * len(self._cache)
        return total_size / (1024 * 1024)
