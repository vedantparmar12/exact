"""
Pydantic models for query classification and decomposition.

This module defines the data structures used for query classification
(conversational vs search) and query decomposition (breaking complex
queries into focused sub-queries).
"""

from pydantic import BaseModel, Field
from typing import Literal


class QueryClassificationResponse(BaseModel):
    """LLM response for query classification."""
    type: Literal["conversational", "search"]
    reasoning: str


class QueryDecompositionResponse(BaseModel):
    """LLM response for query decomposition."""
    sub_queries: list[str] = Field(min_length=2, max_length=3)
    reasoning: str


class ConversationalResponse(BaseModel):
    """Response for conversational queries."""
    message: str
    suggested_queries: list[str] = Field(default_factory=list)
