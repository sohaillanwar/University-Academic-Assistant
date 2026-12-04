"""Central configuration for the University Academic Assistant backend.

Values can be overridden with environment variables. The defaults preserve
the current local Windows project setup and Chroma collection name.
"""
from __future__ import annotations

import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("UAA_DATA_DIR", str(BASE_DIR / "data"))).expanduser()
UPLOAD_DIR = Path(os.getenv("UAA_UPLOAD_DIR", str(BASE_DIR / "uploads"))).expanduser()
VECTOR_DB_DIR = Path(
    os.getenv("UAA_VECTOR_DB_DIR", str(BASE_DIR / "vector_db"))
).expanduser()

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
OLLAMA_TEMPERATURE = float(os.getenv("OLLAMA_TEMPERATURE", "0"))
OLLAMA_NUM_PREDICT = int(os.getenv("OLLAMA_NUM_PREDICT", "1024"))
OLLAMA_TIMEOUT_SECONDS = int(os.getenv("OLLAMA_TIMEOUT_SECONDS", "180"))

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL", "BAAI/bge-small-en-v1.5"
)
EMBEDDING_DEVICE = os.getenv("EMBEDDING_DEVICE", "cpu")
NORMALIZE_EMBEDDINGS = (
    os.getenv("NORMALIZE_EMBEDDINGS", "true").lower() == "true"
)

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "500"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "100"))
CHROMA_COLLECTION = os.getenv(
    "CHROMA_COLLECTION", "university_documents"
)

RETRIEVAL_TOP_K = int(os.getenv("RETRIEVAL_TOP_K", "5"))
# Chroma relevance scores are model/store dependent. Keep this configurable;
# 0.0 disables threshold filtering until it is calibrated on your own questions.
RAG_MIN_RELEVANCE = float(os.getenv("RAG_MIN_RELEVANCE", "0.0"))
MAX_CONTEXT_CHARACTERS = int(os.getenv("MAX_CONTEXT_CHARACTERS", "18000"))
MAX_QUESTION_LENGTH = int(os.getenv("MAX_QUESTION_LENGTH", "2000"))

ALLOWED_EXTENSIONS = {".pdf"}
MAX_UPLOAD_SIZE_MB = int(os.getenv("MAX_UPLOAD_SIZE_MB", "20"))
MAX_UPLOAD_SIZE_BYTES = MAX_UPLOAD_SIZE_MB * 1024 * 1024

API_TITLE = "University Academic Assistant API"
API_VERSION = "2.0.0"
API_DESCRIPTION = (
    "Document-grounded university assistant powered by retrieval-augmented "
    "generation and a locally hosted language model."
)

for directory in (DATA_DIR, UPLOAD_DIR, VECTOR_DB_DIR):
    directory.mkdir(parents=True, exist_ok=True)

if CHUNK_SIZE <= 0:
    raise ValueError("CHUNK_SIZE must be greater than zero.")
if CHUNK_OVERLAP < 0 or CHUNK_OVERLAP >= CHUNK_SIZE:
    raise ValueError("CHUNK_OVERLAP must be >= 0 and smaller than CHUNK_SIZE.")
if RETRIEVAL_TOP_K < 1:
    raise ValueError("RETRIEVAL_TOP_K must be at least 1.")
