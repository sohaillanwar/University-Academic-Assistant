"""Chat API endpoints."""
from __future__ import annotations

import logging
import uuid

from fastapi import APIRouter, HTTPException, Request, status

from backend.models.chat import ChatRequest, ChatResponse
from backend.services.rag_service import get_rag_service

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Academic Assistant"])


@router.post(
    "/chat",
    response_model=ChatResponse,
    summary="Ask a question about indexed university documents",
)
def chat(payload: ChatRequest, request: Request) -> ChatResponse:
    request_id = getattr(request.state, "request_id", uuid.uuid4().hex[:12])
    try:
        result = get_rag_service().ask(
            question=payload.question,
            category=payload.category,
            top_k=payload.top_k,
            request_id=request_id,
        )
        return ChatResponse(**result)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        logger.exception("Chat request failed: %s", request_id)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "The academic assistant could not process this request. "
                "Check the backend logs, ChromaDB, embedding model, and Ollama."
            ),
        ) from exc
