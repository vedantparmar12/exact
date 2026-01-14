"""
Query classifier for distinguishing conversational queries from search queries.

Uses a hybrid approach: fast rule-based classification first, with LLM fallback
for ambiguous cases using Azure OpenAI.
"""

import os
import re
import json
import logging
from dataclasses import dataclass
from typing import Literal
from pathlib import Path

from dotenv import load_dotenv
from openai import AsyncAzureOpenAI

from .query_models import QueryClassificationResponse

# Load environment variables
_env_path = Path(__file__).parent.parent.parent / ".env"
if _env_path.exists():
    load_dotenv(_env_path)

logger = logging.getLogger(__name__)


@dataclass
class QueryClassification:
    """Result of query classification."""
    query_type: Literal["conversational", "search", "ambiguous"]
    confidence: float  # 0.0 to 1.0
    method: Literal["rule_based", "llm"]
    reasoning: str


class QueryClassifier:
    """
    Hybrid query classifier using rule-based patterns and LLM fallback.

    Strategy:
    1. Try rule-based classification first (fast, free)
    2. If confidence < 0.8, use LLM for final decision
    """

    # Rule-based patterns for conversational queries
    CONVERSATIONAL_PATTERNS = [
        r"^(hi|hello|hey|greetings|yo|sup)\b",
        r"^(what can you do|what are you|who are you)\??$",
        r"^(help|how does this work|how do i use this)\??$",
        r"^(thanks|thank you|thx|bye|goodbye|see ya)\b",
    ]

    # Indicators that suggest a search query
    SEARCH_INDICATORS = [
        r"\b(find|search|look for|locate|get|fetch)\b",
        r"\b(show me|tell me about|what is|what are|what's)\b",
        r"\b(document|file|folder|contract|agreement|pdf|docx)\b",
        r"\b(price|cost|date|name|amount|value|total)\b",
        r"\b(who|when|where|why|how much|how many)\b",
        r"\b(list|summarize|extract|analyze|compare)\b",
    ]

    def __init__(self):
        """Initialize the classifier with Azure OpenAI client."""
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
            logger.warning("Azure OpenAI credentials not found. LLM classification will be disabled.")

    async def classify(self, query: str) -> QueryClassification:
        """
        Classify a query as conversational or search.

        Args:
            query: The user's query string

        Returns:
            QueryClassification with type, confidence, method, and reasoning
        """
        # First try rule-based classification
        classification = await self._rule_based_classify(query)

        # If confidence is high enough, use rule-based result
        if classification.confidence >= 0.8:
            return classification

        # Otherwise, use LLM for more accurate classification (if available)
        if self._client is None:
            # No LLM available, return rule-based result
            return classification

        try:
            return await self._llm_classify(query)
        except Exception as e:
            logger.error(f"LLM classification failed: {e}")
            # Default to search on error (safer than missing a search)
            return QueryClassification(
                query_type="search",
                confidence=0.5,
                method="llm",
                reasoning="LLM classification failed, defaulting to search"
            )

    async def _rule_based_classify(self, query: str) -> QueryClassification:
        """
        Classify query using pattern matching.

        Fast, free, but less accurate for complex queries.
        """
        query_lower = query.lower().strip()

        # Check for conversational patterns
        conversational_matches = sum(
            1 for pattern in self.CONVERSATIONAL_PATTERNS
            if re.search(pattern, query_lower, re.IGNORECASE)
        )

        # Check for search indicators
        search_matches = sum(
            1 for pattern in self.SEARCH_INDICATORS
            if re.search(pattern, query_lower, re.IGNORECASE)
        )

        # Decision logic
        if conversational_matches > 0 and search_matches == 0:
            # Clear conversational query
            return QueryClassification(
                query_type="conversational",
                confidence=0.95,
                method="rule_based",
                reasoning=f"Matched {conversational_matches} conversational pattern(s)"
            )

        if search_matches > 0:
            # Has search indicators, likely a search query
            return QueryClassification(
                query_type="search",
                confidence=0.85 if search_matches >= 2 else 0.75,
                method="rule_based",
                reasoning=f"Found {search_matches} search indicator(s)"
            )

        # Ambiguous - no clear signals
        return QueryClassification(
            query_type="ambiguous",
            confidence=0.5,
            method="rule_based",
            reasoning="No clear conversational or search indicators"
        )

    async def _llm_classify(self, query: str) -> QueryClassification:
        """
        Classify query using Azure OpenAI LLM.

        More accurate but slower and costs tokens.
        """
        prompt = f"""Classify this user query as either "conversational" or "search".

conversational: Greetings, small talk, asking about capabilities, general chat
search: Questions about documents, requests to find information, file-related queries

Query: "{query}"

Respond with JSON: {{"type": "conversational" | "search", "reasoning": "..."}}"""

        try:
            response = await self._client.chat.completions.create(
                model=self._deployment_name,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.3,
            )

            if response.choices and response.choices[0].message.content:
                result = QueryClassificationResponse.model_validate_json(
                    response.choices[0].message.content
                )
                return QueryClassification(
                    query_type=result.type,
                    confidence=0.95,
                    method="llm",
                    reasoning=result.reasoning
                )
        except Exception as e:
            logger.error(f"LLM classification error: {e}")
            raise

        # Fallback if no response
        return QueryClassification(
            query_type="search",
            confidence=0.5,
            method="llm",
            reasoning="No valid response from LLM, defaulting to search"
        )
