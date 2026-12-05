# University Academic Assistant

An AI-powered university study assistant built with **Retrieval-Augmented Generation (RAG)**. Ask questions about university PDFs and receive answers grounded in retrieved document content, with source references.

**Developed by Sohail Anwar**

- **Live frontend:** https://ragbasedai.netlify.app/
- **GitHub repository:** https://github.com/sohaillanwar/University-Academic-Assistant

## Overview

The application uses a locally running **Ollama** model for answer generation. PDF documents are processed, split into chunks, embedded, and stored in **ChromaDB**. When a student asks a question, the backend retrieves relevant chunks and supplies them as context to the local language model.

The hosted web frontend is deployed on Netlify. The API, vector database, and Ollama model run on the developer's laptop; a Cloudflare Tunnel can provide a temporary public route to the local API.

## Features

- Ask natural-language questions about university study materials
- Retrieval-Augmented Generation (RAG) over PDF documents
- Local LLM inference with Ollama (configured model: `llama3.2:3b`)
- Semantic retrieval with ChromaDB and Hugging Face embeddings
- FastAPI backend with interactive API documentation
- Source-document references in answers
- Web frontend deployed on Netlify
- Optional Cloudflare Tunnel connection between the hosted frontend and local API
- Streamlit frontend available for local use

## Technology stack

| Layer | Technologies |
|---|---|
| LLM runtime | Ollama, Llama 3.2 3B |
| RAG / orchestration | LangChain |
| Embeddings | Hugging Face, `BAAI/bge-small-en-v1.5` |
| Vector database | ChromaDB |
| Backend API | Python, FastAPI, Uvicorn |
| Web frontend | HTML, CSS, JavaScript |
| Local frontend | Streamlit |
| Hosting / connectivity | Netlify, Cloudflare Tunnel |

## Project structure

```text
University-Academic-Assistant/
├── backend/
│   ├── api/
│   ├── models/
│   ├── rag/
│   ├── services/
│   ├── app.py
│   ├── config.py
│   └── ingest.py
├── data/
│   └── syllabus/
├── frontend/
│   └── streamlit_app.py
├── web/
│   ├── app.js
│   ├── index.html
│   └── style.css
├── LICENSE
├── requirements.txt
└── README.md
```

## Run locally on Windows

### 1. Open the project

Open PowerShell in the project directory:

```powershell
cd D:\University-Academic-Assistant
```

Activate your existing virtual environment (use its actual folder name):

```powershell
.\venv_new\Scripts\Activate.ps1
```

### 2. Install Python dependencies

```powershell
python -m pip install -r requirements.txt
```

### 3. Start Ollama

Install Ollama for Windows if it is not already installed. Pull the configured model:

```powershell
ollama pull llama3.2:3b
ollama list
```

Ollama should remain running in the background.

### 4. Add and index PDF documents

Place your university PDF files in the appropriate folder under `data/` (for example, `data/syllabus/`). Then run:

```powershell
python -m backend.ingest
```

Run ingestion after adding or changing source PDFs so the vector database reflects the documents.

### 5. Start the FastAPI backend

In a PowerShell terminal, from the project root:

```powershell
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

Useful local endpoints:

- API status: http://127.0.0.1:8000/
- API documentation: http://127.0.0.1:8000/docs

### 6. Run the Streamlit frontend (optional)

Open another terminal, activate the environment, and run:

```powershell
python -m streamlit run frontend/streamlit_app.py
```

## Use the Netlify web frontend with your local backend

The Netlify site hosts the web interface; it does **not** host Ollama or the Python backend.

1. Start Ollama and the FastAPI backend on your laptop.
2. In another terminal, start a Cloudflare Quick Tunnel:

   ```powershell
   cloudflared tunnel --url http://127.0.0.1:8000
   ```

3. Copy the HTTPS `trycloudflare.com` URL printed by Cloudflare.
4. Open https://ragbasedai.netlify.app/ and open **Connection settings**.
5. Paste the Cloudflare HTTPS URL as the FastAPI base URL. Do not append `/chat`.
6. Test the connection and save the setting.

**Important:** A Cloudflare Quick Tunnel URL is temporary and can change when the tunnel restarts. Keep the backend and tunnel processes running while using the hosted frontend. The laptop must remain powered on and connected to the internet.

## Security notes

This setup is intended for development and demonstration. A public tunnel can make your local API reachable from the internet. CORS is not authentication. Before inviting public users, implement API authentication, rate limiting, request validation, and appropriate access controls. Do not expose secrets in frontend code or commit credentials, virtual environments, logs, uploaded private documents, or local runtime data.

## Current deployment

- Frontend: Netlify
- Backend: runs locally on the developer's laptop
- LLM: Ollama running locally
- Public API connectivity for demos: Cloudflare Tunnel

## License

This project is licensed under the **MIT License**. You may use, copy, modify, merge, publish, distribute, sublicense, and sell copies of the software, subject to the conditions in the [LICENSE](LICENSE) file.

Copyright © 2026 Sohail Anwar.
