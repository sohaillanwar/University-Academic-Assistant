# Backend Upgrade — University Academic Assistant

This backend upgrade is based on the actual Python source files in the project
ZIP that was previously supplied. It preserves the current project layout,
Ollama model default (`llama3.2:3b`), embedding model
(`BAAI/bge-small-en-v1.5`), Chroma collection (`university_documents`), and
the existing `POST /chat` request/response compatibility.

## Main changes

- Page-level PDF extraction, so new indexed chunks can carry page numbers.
- File SHA-256 metadata for identifying changed PDFs.
- Improved chunk metadata and deterministic chunk IDs.
- Safer per-source update: insert current chunk IDs first, then delete stale IDs.
- Fixes the duplicate `add_or_update_chunks()` method in the old vector store.
- Retrieval with relevance scores and optional category / top-k filtering.
- Configurable relevance threshold. Default is `0.0` (disabled) because score
  calibration depends on the embedding model and the actual university corpus.
- Context size limit and stricter document-grounded prompt.
- Source details with category, page, chunk ID, and relevance score.
- Health endpoint and read-only indexed-document metadata endpoint.
- Request IDs, timing headers, logging, validation, and controlled API errors.
- Environment-based settings while retaining your previous defaults.

## Backup before replacing files

Stop Streamlit and FastAPI. Make a copy of the entire `vector_db` folder.
Do not delete the existing vector database.

Replace the `backend` folder with the `backend` folder from this package.
Keep your existing `data`, `uploads`, `vector_db`, frontend, and virtual
environment folders.

## Dependencies

From your activated virtual environment:

```powershell
pip install fastapi "uvicorn[standard]" pydantic pymupdf
pip install langchain langchain-community langchain-text-splitters
pip install langchain-ollama sentence-transformers chromadb
```

Use your existing compatible dependency versions if the environment already
works. Do not randomly upgrade every package at once.

## Run the backend

From the project root:

```powershell
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000 --reload
```

Open:

- `http://127.0.0.1:8000/`
- `http://127.0.0.1:8000/health`
- `http://127.0.0.1:8000/documents`
- `http://127.0.0.1:8000/docs`

## Re-index PDFs to add page-level metadata

The old Chroma records may not have accurate page numbers. New page-level
metadata is created only when documents are ingested with this upgraded loader.

First make sure `vector_db` is backed up, then run:

```powershell
python -m backend.ingest
```

This updates sources that are found under the configured `data` folder. It
does not globally rebuild the collection. Existing records for unrelated
sources remain in the collection.

The update operation is safer than the old delete-then-add method, but no
database operation is a substitute for a backup. Test with a copy if the
database contains irreplaceable work.

## API compatibility

Existing request:

```json
{"question": "What topics are in Unit 1?"}
```

Optional filters:

```json
{"question": "What topics are in Unit 1?", "category": "syllabus", "top_k": 6}
```

Response remains compatible with the existing Streamlit frontend:

```json
{
  "answer": "Answer text...",
  "sources": ["Course Syllabus.pdf"],
  "source_details": [],
  "retrieval_count": 3,
  "latency_seconds": 1.23,
  "request_id": "example-id"
}
```

The frontend may continue reading `answer` and `sources`; the additional fields
are optional enhancements for a later frontend integration.

## Important limitations

- Page-level references apply to newly ingested chunks. Legacy Chroma records
  keep their existing metadata until their source PDFs are re-ingested.
- The default relevance threshold is disabled. Evaluate real questions and
  tune `RAG_MIN_RELEVANCE` before enabling filtering.
- The API's `/documents` route reports indexed metadata only. It does not
  upload, delete, or modify files.
- CORS is configured for local Streamlit. Public deployment needs explicit
  origin restrictions, authentication, rate limiting, and network security.
- `health` reports the configured Ollama model name; it does not guarantee the
  model is installed or the Ollama daemon is reachable.
