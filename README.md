# University Academic Assistant

Ask questions about university PDF documents through a local RAG pipeline. The
backend retrieves relevant chunks from ChromaDB, then asks a local Ollama model
to answer using only those chunks.

## Run locally

1. Install dependencies: `venv\\Scripts\\pip install -r requirements.txt`
2. Install and run Ollama, then fetch the configured model:
   `ollama pull llama3.2:3b`
3. Put PDF documents in `data/syllabus/` and build the index:
   `venv\\Scripts\\python -m backend.ingest`
4. Start the API: `venv\\Scripts\\uvicorn backend.app:app --reload`
5. In another terminal, start the UI:
   `venv\\Scripts\\streamlit run frontend/streamlit_app.py`

The API documentation is available at `http://127.0.0.1:8000/docs` while the
backend is running. Set `ACADEMIC_ASSISTANT_API_URL` before starting Streamlit
to point the UI at a different API address.
