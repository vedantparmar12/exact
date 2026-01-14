"""
Query decomposer for breaking complex queries into focused sub-queries.

Uses Gemini LLM to intelligently decompose queries for parallel processing
and more focused document exploration.
"""

import logging
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from google.genai import Client as GenAIClient
from google.genai.types import Content, Part

from .query_models import QueryDecompositionResponse

# Load environment variables
_env_path = Path(__file__).parent.parent.parent / ".env"
if _env_path.exists():
    load_dotenv(_env_path)

logger = logging.getLogger(__name__)


@dataclass
class DecomposedQuery:
    """Result of query decomposition."""
    original_query: str
    sub_queries: list[str]  # 2-3 focused sub-queries
    reasoning: str
    tokens_used: int = 0


class QueryDecomposer:
    """
    LLM-based query decomposer for parallel document exploration.

    Uses Gemini Flash to intelligently break down complex queries.
    """

    def __init__(self):
        """Initialize the decomposer with Gemini client."""
        self._client = GenAIClient()

    async def decompose(self, query: str) -> DecomposedQuery:
        """
        Decompose a query into 2-3 focused sub-queries.

        Args:
            query: The user's original query

        Returns:
            DecomposedQuery with original query, sub-queries, and reasoning
        """
        try:
            return await self._llm_decompose(query)
        except Exception as e:
            logger.error(f"Query decomposition failed: {e}")
            # Fallback: use original query as single sub-query
            return DecomposedQuery(
                original_query=query,
                sub_queries=[query],
                reasoning="Decomposition failed, using original query",
                tokens_used=0
            )

    async def _llm_decompose(self, query: str) -> DecomposedQuery:
        """
        Use Gemini LLM to decompose the query.

        Cost: ~$0.00015 per decomposition
        """
        prompt = f"""Break down this query into 2-3 focused sub-queries for parallel document search.

Guidelines:
- Each sub-query should target a specific piece of information
- Sub-queries should be independent (can be answered separately)
- Use clear, specific language
- Avoid redundancy between sub-queries
- Keep sub-queries concise and focused

Original Query: "{query}"

Respond with JSON:
{{
  "sub_queries": ["query1", "query2", "query3"],
  "reasoning": "brief explanation of the decomposition"
}}"""

        response = await self._client.aio.models.generate_content(
            model="gemini-2.0-flash",
            contents=[Content(role="user", parts=[Part.from_text(text=prompt)])],
            config={
                "response_mime_type": "application/json",
                "response_schema": QueryDecompositionResponse,
            },
        )

        if response.text:
            result = QueryDecompositionResponse.model_validate_json(response.text)

            # Track token usage if available
            tokens_used = 0
            if response.usage_metadata:
                tokens_used = (
                    (response.usage_metadata.prompt_token_count or 0) +
                    (response.usage_metadata.candidates_token_count or 0)
                )

            return DecomposedQuery(
                original_query=query,
                sub_queries=result.sub_queries,
                reasoning=result.reasoning,
                tokens_used=tokens_used
            )

        # Fallback if no response
        return DecomposedQuery(
            original_query=query,
            sub_queries=[query],
            reasoning="No valid response from LLM, using original query",
            tokens_used=0
        )
