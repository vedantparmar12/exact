"""
Query decomposer for breaking complex queries into focused sub-queries.

Uses Azure OpenAI LLM to intelligently decompose queries for parallel processing
and more focused document exploration.
"""

import os
import logging
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from openai import AsyncAzureOpenAI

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

    Uses Azure OpenAI to intelligently break down complex queries.
    """

    def __init__(self):
        """Initialize the decomposer with Azure OpenAI client."""
        api_key = os.getenv("AZURE_OPENAI_API_KEY")
        azure_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT")

        if api_key and azure_endpoint and deployment_name:
            self._client = AsyncAzureOpenAI(
                api_key=api_key,
                azure_endpoint=azure_endpoint,
                api_version="2024-08-01-preview"
            )
            self._deployment_name = deployment_name
        else:
            self._client = None
            self._deployment_name = None
            logger.warning("Azure OpenAI credentials not found. Query decomposition will be disabled.")

    async def decompose(self, query: str) -> DecomposedQuery:
        """
        Decompose a query into 2-3 focused sub-queries.

        Args:
            query: The user's original query

        Returns:
            DecomposedQuery with original query, sub-queries, and reasoning
        """
        # If no LLM available, use original query
        if self._client is None:
            return DecomposedQuery(
                original_query=query,
                sub_queries=[query],
                reasoning="Azure OpenAI not configured, using original query",
                tokens_used=0
            )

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
        Use Azure OpenAI LLM to decompose the query.

        Cost: Depends on Azure OpenAI pricing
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

        response = await self._client.chat.completions.create(
            model=self._deployment_name,
            messages=[
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.5,
        )

        if response.choices and response.choices[0].message.content:
            result = QueryDecompositionResponse.model_validate_json(
                response.choices[0].message.content
            )

            # Track token usage if available
            tokens_used = 0
            if response.usage:
                tokens_used = response.usage.total_tokens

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
