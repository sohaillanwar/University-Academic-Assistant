"""Semantic retrieval and source conversion helpers."""
from __future__ import annotations

from typing import Any

from langchain_community.vectorstores import Chroma

from backend.config import (
    CHROMA_COLLECTION,
    RETRIEVAL_TOP_K,
    VECTOR_DB_DIR,
)
from backend.utils.logging_config import get_logger

logger = get_logger(__name__)


class Retriever:
    def __init__(self, embedding) -> None:
        self.db = Chroma(
            persist_directory=str(VECTOR_DB_DIR),
            embedding_function=embedding,
            collection_name=CHROMA_COLLECTION,
        )

    @staticmethod
    def _validate_query(query: str, k: int) -> tuple[str, int]:
        cleaned = query.strip()
        if not cleaned:
            return "", 0
        if k < 1:
            raise ValueError("k must be at least 1.")
        return cleaned, min(k, 20)

    def search(
        self,
        query: str,
        k: int = RETRIEVAL_TOP_K,
        category: str | None = None,
    ):
        cleaned, limit = self._validate_query(query, k)
        if not cleaned:
            return []

        kwargs: dict[str, Any] = {"k": limit}
        if category:
            kwargs["filter"] = {"category": category}
        documents = self.db.similarity_search(cleaned, **kwargs)
        logger.debug("Retrieved %d chunks for query", len(documents))
        return documents

    def search_with_scores(
        self,
        query: str,
        k: int = RETRIEVAL_TOP_K,
        category: str | None = None,
    ):
        cleaned, limit = self._validate_query(query, k)
        if not cleaned:
            return []

        kwargs: dict[str, Any] = {"k": limit}
        if category:
            kwargs["filter"] = {"category": category}
        return self.db.similarity_search_with_relevance_scores(cleaned, **kwargs)

    def get_database_count(self) -> int:
        return int(self.db._collection.count())

    def list_categories(self) -> list[str]:
        result = self.db.get(include=["metadatas"])
        categories = {
            str(metadata.get("category", "general"))
            for metadata in (result.get("metadatas") or [])
        }
        return sorted(categories)

    def list_sources(self) -> list[dict[str, Any]]:
        result = self.db.get(include=["metadatas"])
        grouped: dict[str, dict[str, Any]] = {}
        for metadata in result.get("metadatas") or []:
            filepath = str(metadata.get("filepath", "Unknown"))
            source = grouped.setdefault(
                filepath,
                {
                    "filename": metadata.get("filename", "Unknown"),
                    "filepath": filepath,
                    "category": metadata.get("category", "general"),
                    "chunks": 0,
                },
            )
            source["chunks"] += 1
        return sorted(grouped.values(), key=lambda item: item["filename"].casefold())
