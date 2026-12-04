"""Embedding model wrapper shared by indexing and retrieval."""
from __future__ import annotations

from functools import lru_cache

from langchain_community.embeddings import HuggingFaceEmbeddings

from backend.config import (
    EMBEDDING_DEVICE,
    EMBEDDING_MODEL,
    NORMALIZE_EMBEDDINGS,
)
from backend.utils.logging_config import get_logger

logger = get_logger(__name__)


class EmbeddingModel:
    """Create one embedding instance and reuse it within the process."""

    def __init__(self) -> None:
        logger.info("Loading embedding model: %s on %s", EMBEDDING_MODEL, EMBEDDING_DEVICE)
        self.embedding = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={"device": EMBEDDING_DEVICE},
            encode_kwargs={"normalize_embeddings": NORMALIZE_EMBEDDINGS},
        )

    def get_embedding(self):
        return self.embedding


@lru_cache(maxsize=1)
def get_embedding_model():
    """Cached process-wide embedding object."""
    return EmbeddingModel().get_embedding()
