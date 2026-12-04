"""ChromaDB persistence with deterministic IDs and safer source replacement."""
from __future__ import annotations

import hashlib
from collections import defaultdict
from typing import Any

from langchain_community.vectorstores import Chroma

from backend.config import CHROMA_COLLECTION, VECTOR_DB_DIR
from backend.utils.logging_config import get_logger

logger = get_logger(__name__)


class VectorStore:
    """Manage the project's existing Chroma collection.

    New records are inserted/upserted before stale IDs for the same filepath
    are removed. This reduces the chance of losing a source if embedding or
    insertion fails. Existing collection data is never globally cleared here.
    """

    def __init__(self, embedding) -> None:
        self.embedding = embedding
        VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)
        self.db = Chroma(
            persist_directory=str(VECTOR_DB_DIR),
            embedding_function=self.embedding,
            collection_name=CHROMA_COLLECTION,
        )

    @staticmethod
    def _stable_id(filepath: str, page: Any, chunk_id: Any, text: str) -> str:
        raw = f"{filepath}|{page}|{chunk_id}|{text}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def _prepare_chunks(
        self,
        chunks: list[dict[str, Any]],
    ) -> tuple[list[str], list[dict[str, Any]], list[str]]:
        texts: list[str] = []
        metadatas: list[dict[str, Any]] = []
        ids: list[str] = []

        for chunk in chunks:
            text = str(chunk.get("text", "")).strip()
            if not text:
                continue

            filepath = str(chunk.get("filepath") or chunk.get("filename") or "Unknown")
            page = chunk.get("page")
            chunk_id = chunk.get("chunk_id", 0)

            metadata: dict[str, Any] = {
                "filename": str(chunk.get("filename", "Unknown")),
                "filepath": filepath,
                "category": str(chunk.get("category", "general")),
                "chunk_id": str(chunk_id),
            }
            if page is not None:
                metadata["page"] = int(page)
            if chunk.get("pages") is not None:
                metadata["pages"] = int(chunk["pages"])
            if chunk.get("file_hash"):
                metadata["file_hash"] = str(chunk["file_hash"])
            if chunk.get("start_index") is not None:
                metadata["start_index"] = int(chunk["start_index"])

            texts.append(text)
            metadatas.append(metadata)
            ids.append(self._stable_id(filepath, page, chunk_id, text))

        return texts, metadatas, ids

    @staticmethod
    def _group_indices(metadatas: list[dict[str, Any]]) -> dict[str, list[int]]:
        groups: dict[str, list[int]] = defaultdict(list)
        for index, metadata in enumerate(metadatas):
            groups[metadata["filepath"]].append(index)
        return groups

    def add_or_update_chunks(self, chunks: list[dict[str, Any]]) -> int:
        if not chunks:
            raise ValueError("Cannot index zero chunks.")

        texts, metadatas, ids = self._prepare_chunks(chunks)
        if not texts:
            raise ValueError("No valid text chunks were supplied.")

        groups = self._group_indices(metadatas)
        total = 0

        for filepath, indexes in groups.items():
            source_texts = [texts[index] for index in indexes]
            source_metadata = [metadatas[index] for index in indexes]
            source_ids = [ids[index] for index in indexes]

            # Capture the old IDs before upserting the new version.
            old_result = self.db.get(
                where={"filepath": filepath},
                include=["metadatas"],
            )
            old_ids = set(old_result.get("ids") or [])

            # Chroma add_texts with deterministic IDs updates matching IDs.
            self.db.add_texts(
                texts=source_texts,
                metadatas=source_metadata,
                ids=source_ids,
            )

            keep_ids = set(source_ids)
            stale_ids = list(old_ids - keep_ids)
            if stale_ids:
                self.db.delete(ids=stale_ids)

            total += len(source_ids)
            logger.info(
                "Indexed %d chunks for %s; removed %d stale chunks",
                len(source_ids),
                filepath,
                len(stale_ids),
            )

        logger.info("Total chunks indexed or updated: %d", total)
        return total

    def get_count(self) -> int:
        return int(self.db._collection.count())

    def list_sources(self) -> list[dict[str, Any]]:
        result = self.db.get(include=["metadatas"])
        grouped: dict[str, dict[str, Any]] = {}
        for metadata in result.get("metadatas") or []:
            filepath = str(metadata.get("filepath", "Unknown"))
            item = grouped.setdefault(
                filepath,
                {
                    "filename": metadata.get("filename", "Unknown"),
                    "filepath": filepath,
                    "category": metadata.get("category", "general"),
                    "chunks": 0,
                },
            )
            item["chunks"] += 1
        return sorted(grouped.values(), key=lambda item: item["filename"].casefold())

    def delete_source(self, filepath: str) -> int:
        """Delete chunks for one exact filepath only."""
        result = self.db.get(
            where={"filepath": filepath},
            include=["metadatas"],
        )
        ids = result.get("ids") or []
        if ids:
            self.db.delete(ids=ids)
        return len(ids)

    def rebuild_vector_db(self, chunks: list[dict[str, Any]]) -> int:
        """Explicit destructive rebuild. Call only after a verified backup."""
        if not chunks:
            raise ValueError("Refusing to rebuild the collection with zero chunks.")
        self.db.delete_collection()
        self.db = Chroma(
            persist_directory=str(VECTOR_DB_DIR),
            embedding_function=self.embedding,
            collection_name=CHROMA_COLLECTION,
        )
        return self.add_or_update_chunks(chunks)
