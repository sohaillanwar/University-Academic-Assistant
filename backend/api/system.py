"""Read-only system and knowledge-base endpoints."""
from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException

from backend.config import API_VERSION, OLLAMA_MODEL, VECTOR_DB_DIR
from backend.models.chat import HealthResponse
from backend.services.rag_service import get_rag_service

logger = logging.getLogger(__name__)
router = APIRouter(tags=["System"])


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    try:
        count = get_rag_service().pipeline.retriever.get_database_count()
        return HealthResponse(
            status="ok",
            message="University Academic Assistant API is running.",
            version=API_VERSION,
            vector_database=str(VECTOR_DB_DIR),
            indexed_chunks=count,
            ollama_configured_model=OLLAMA_MODEL,
        )
    except Exception:
        logger.exception("Health check could not read the vector database.")
        return HealthResponse(
            status="degraded",
            message="API is running, but the vector database could not be checked.",
            version=API_VERSION,
            vector_database=str(VECTOR_DB_DIR),
            indexed_chunks=None,
            ollama_configured_model=OLLAMA_MODEL,
        )


@router.get("/documents")
def documents() -> dict:
    """List indexed source metadata; does not expose document contents."""
    try:
        service = get_rag_service()
        return {
            "count": service.pipeline.retriever.get_database_count(),
            "sources": service.pipeline.retriever.list_sources(),
            "categories": service.pipeline.retriever.list_categories(),
        }
    except Exception as exc:
        logger.exception("Could not list indexed documents.")
        raise HTTPException(
            status_code=503,
            detail="Could not read indexed document metadata.",
        ) from exc
