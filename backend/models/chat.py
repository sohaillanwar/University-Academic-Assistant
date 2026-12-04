"""Pydantic request and response schemas."""
from __future__ import annotations

from pydantic import BaseModel, Field, field_validator

from backend.config import MAX_QUESTION_LENGTH


class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        max_length=MAX_QUESTION_LENGTH,
        description="Question about information in the indexed university documents.",
    )
    category: str | None = Field(
        default=None,
        max_length=100,
        description="Optional document category filter, e.g. syllabus or notices.",
    )
    top_k: int | None = Field(
        default=None,
        ge=1,
        le=12,
        description="Optional number of chunks to retrieve.",
    )

    @field_validator("question")
    @classmethod
    def validate_question(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Question must not be blank.")
        return cleaned

    @field_validator("category")
    @classmethod
    def clean_category(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None


class SourceDetail(BaseModel):
    filename: str
    category: str = "general"
    page: int | None = None
    chunk_id: str | None = None
    relevance_score: float | None = None


class ChatResponse(BaseModel):
    answer: str
    sources: list[str] = Field(default_factory=list)
    source_details: list[SourceDetail] = Field(default_factory=list)
    retrieval_count: int = 0
    latency_seconds: float | None = None
    request_id: str | None = None


class HealthResponse(BaseModel):
    status: str
    message: str
    version: str
    vector_database: str
    indexed_chunks: int | None = None
    ollama_configured_model: str


class ErrorResponse(BaseModel):
    detail: str
    request_id: str | None = None
