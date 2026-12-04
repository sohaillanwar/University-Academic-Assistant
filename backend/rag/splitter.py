"""Chunk page-level PDF records while retaining source metadata."""
from __future__ import annotations

from typing import Any

from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.config import CHUNK_OVERLAP, CHUNK_SIZE
from backend.utils.logging_config import get_logger

logger = get_logger(__name__)


class DocumentSplitter:
    def __init__(
        self,
        chunk_size: int = CHUNK_SIZE,
        chunk_overlap: int = CHUNK_OVERLAP,
    ) -> None:
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive.")
        if chunk_overlap < 0 or chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap must be smaller than chunk_size.")

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
            add_start_index=True,
        )

    def split_documents(
        self,
        documents: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        chunks: list[dict[str, Any]] = []
        for document in documents:
            text = str(document.get("text", "")).strip()
            if not text:
                continue

            split_texts = self.splitter.split_text(text)
            for index, chunk_text in enumerate(split_texts):
                if not chunk_text.strip():
                    continue
                chunks.append(
                    {
                        "filename": document.get("filename", "Unknown"),
                        "filepath": document.get(
                            "filepath", document.get("filename", "Unknown")
                        ),
                        "category": document.get("category", "general"),
                        "page": document.get("page"),
                        "pages": document.get("pages"),
                        "file_hash": document.get("file_hash", ""),
                        "chunk_id": index,
                        "start_index": self._find_start_index(text, chunk_text, index),
                        "text": chunk_text.strip(),
                    }
                )

        logger.info("Created %d text chunks from %d page records", len(chunks), len(documents))
        return chunks

    @staticmethod
    def _find_start_index(source: str, chunk: str, fallback: int) -> int:
        """Best-effort character position for traceability."""
        position = source.find(chunk)
        return position if position >= 0 else fallback
