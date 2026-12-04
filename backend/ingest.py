"""Command-line ingestion entry point.

Run from the project root:
    python -m backend.ingest
"""
from __future__ import annotations

import argparse

from backend.config import DATA_DIR
from backend.rag.embeddings import get_embedding_model
from backend.rag.loader import PDFLoader
from backend.rag.splitter import DocumentSplitter
from backend.rag.vector_store import VectorStore
from backend.utils.logging_config import configure_logging, get_logger

configure_logging()
logger = get_logger(__name__)


def ingest_documents(data_dir=DATA_DIR) -> dict[str, int]:
    logger.info("Starting PDF ingestion from %s", data_dir)

    loader = PDFLoader(data_dir)
    page_records = loader.load_documents()
    if not page_records:
        logger.warning("No extractable PDF pages found. Existing index was not changed.")
        return {"files_or_pages_loaded": 0, "chunks_created": 0, "chunks_indexed": 0}

    chunks = DocumentSplitter().split_documents(page_records)
    if not chunks:
        logger.warning("No chunks generated. Existing index was not changed.")
        return {
            "files_or_pages_loaded": len(page_records),
            "chunks_created": 0,
            "chunks_indexed": 0,
        }

    embedding = get_embedding_model()
    store = VectorStore(embedding)
    indexed = store.add_or_update_chunks(chunks)

    summary = {
        "files_or_pages_loaded": len(page_records),
        "chunks_created": len(chunks),
        "chunks_indexed": indexed,
    }
    logger.info("Ingestion summary: %s", summary)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Index university PDF documents.")
    parser.add_argument(
        "--data-dir",
        default=str(DATA_DIR),
        help="Folder containing PDFs (default: configured data directory).",
    )
    args = parser.parse_args()
    ingest_documents(args.data_dir)


if __name__ == "__main__":
    main()
