"""Application service layer for the RAG pipeline."""
from __future__ import annotations

from functools import lru_cache
from typing import Any

from backend.rag.pipeline import RAGPipeline


class RAGService:
    def __init__(self, pipeline: RAGPipeline | None = None) -> None:
        self.pipeline = pipeline or RAGPipeline()

    def ask(
        self,
        question: str,
        category: str | None = None,
        top_k: int | None = None,
        request_id: str | None = None,
    ) -> dict[str, Any]:
        return self.pipeline.ask(
            question=question,
            category=category,
            top_k=top_k,
            request_id=request_id,
        )

    def get_index_status(self) -> dict[str, Any]:
        return {
            "indexed_chunks": self.pipeline.retriever.get_database_count(),
            "categories": self.pipeline.retriever.list_categories(),
            "sources": self.pipeline.retriever.list_sources(),
        }


@lru_cache(maxsize=1)
def get_rag_service() -> RAGService:
    """Create the service lazily and reuse it for API requests."""
    return RAGService()
