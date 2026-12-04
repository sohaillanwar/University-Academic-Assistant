"""FastAPI application entry point."""
from __future__ import annotations

import time
import uuid

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.api.chat import router as chat_router
from backend.api.system import router as system_router
from backend.config import API_DESCRIPTION, API_TITLE, API_VERSION
from backend.utils.logging_config import configure_logging, get_logger

configure_logging()
logger = get_logger(__name__)

app = FastAPI(
    title=API_TITLE,
    description=API_DESCRIPTION,
    version=API_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Allow the deployed Netlify frontend and local development frontends.
# CORS is not authentication; add API authentication/rate limiting before
# exposing this backend to unrestricted public traffic.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://ragbasedai.netlify.app",
        "http://localhost:8501",
        "http://127.0.0.1:8501",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Accept", "Authorization"],
)


@app.middleware("http")
async def request_context(request: Request, call_next):
    request_id = uuid.uuid4().hex[:12]
    request.state.request_id = request_id
    started = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Process-Time"] = f"{time.perf_counter() - started:.4f}"
    logger.info(
        "%s %s -> %s request_id=%s",
        request.method,
        request.url.path,
        response.status_code,
        request_id,
    )
    return response


@app.get("/", tags=["System"])
def home() -> dict[str, str]:
    return {
        "message": "API Running Successfully",
        "version": API_VERSION,
        "docs": "/docs",
        "health": "/health",
    }


app.include_router(chat_router)
app.include_router(system_router)


@app.exception_handler(Exception)
async def unexpected_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled API exception on %s", request.url.path)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An unexpected server error occurred.",
            "request_id": getattr(request.state, "request_id", None),
        },
    )
