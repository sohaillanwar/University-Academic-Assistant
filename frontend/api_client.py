"""HTTP client for the University Academic Assistant FastAPI backend.

Only the existing GET / and POST /chat routes are assumed. Optional endpoints
are never called unless explicitly configured by the developer.
"""
from __future__ import annotations

import os
import time
from dataclasses import dataclass
from typing import Any

import requests
from requests import Response
from requests.exceptions import ConnectionError, HTTPError, Timeout, RequestException


DEFAULT_BASE_URL = "http://127.0.0.1:8000"
DEFAULT_TIMEOUT_SECONDS = 120


@dataclass
class ApiResult:
    """Normalized result returned by the API client."""

    ok: bool
    answer: str = ""
    sources: list[str] | None = None
    error: str = ""
    status_code: int | None = None
    elapsed_seconds: float = 0.0
    raw: dict[str, Any] | None = None

    def __post_init__(self) -> None:
        if self.sources is None:
            self.sources = []
        if self.raw is None:
            self.raw = {}


class AcademicApiClient:
    """Small, reusable client for the project's FastAPI service."""

    def __init__(
        self,
        base_url: str | None = None,
        timeout: int | None = None,
        session: requests.Session | None = None,
    ) -> None:
        configured_url = base_url or os.getenv(
            "ACADEMIC_ASSISTANT_API_URL", DEFAULT_BASE_URL
        )
        self.base_url = configured_url.rstrip("/")
        self.timeout = timeout or int(
            os.getenv("ACADEMIC_ASSISTANT_TIMEOUT", DEFAULT_TIMEOUT_SECONDS)
        )
        self.session = session or requests.Session()
        self.session.headers.update(
            {
                "Accept": "application/json",
                "Content-Type": "application/json",
                "User-Agent": "UniversityAcademicAssistant-Frontend/3.0",
            }
        )

    @property
    def chat_url(self) -> str:
        return f"{self.base_url}/chat"

    @property
    def root_url(self) -> str:
        return f"{self.base_url}/"

    def _request(self, method: str, url: str, **kwargs: Any) -> Response:
        """Send an HTTP request using the default timeout unless overridden.

        A caller may pass a shorter timeout for lightweight health checks.
        setdefault prevents the same keyword from being supplied twice.
        """
        kwargs.setdefault("timeout", self.timeout)
        return self.session.request(method, url, **kwargs)

    def check_connection(self) -> tuple[bool, str, float]:
        """Check the known FastAPI root route."""
        started = time.perf_counter()
        try:
            response = self._request("GET", self.root_url, timeout=8)
            elapsed = time.perf_counter() - started
            response.raise_for_status()
            return True, "FastAPI is reachable.", elapsed
        except ConnectionError:
            return False, "Cannot connect to FastAPI. Start the backend server.", (
                time.perf_counter() - started
            )
        except Timeout:
            return False, "FastAPI health check timed out.", (
                time.perf_counter() - started
            )
        except HTTPError as exc:
            return False, f"FastAPI returned an HTTP error: {exc}", (
                time.perf_counter() - started
            )
        except RequestException as exc:
            return False, f"Connection check failed: {exc}", (
                time.perf_counter() - started
            )

    @staticmethod
    def _normalize_sources(value: Any) -> list[str]:
        if value is None:
            return []
        if isinstance(value, str):
            return [value] if value.strip() else []
        if isinstance(value, (list, tuple, set)):
            return [str(item).strip() for item in value if str(item).strip()]
        return [str(value)]

    def ask(self, question: str) -> ApiResult:
        """Send a question to the existing POST /chat endpoint."""
        cleaned = question.strip()
        if not cleaned:
            return ApiResult(ok=False, error="Please enter a question.")

        started = time.perf_counter()
        try:
            response = self._request(
                "POST",
                self.chat_url,
                json={"question": cleaned},
            )
            elapsed = time.perf_counter() - started
            response.raise_for_status()
            payload = response.json()

            if not isinstance(payload, dict):
                return ApiResult(
                    ok=False,
                    error="The backend returned an unexpected response format.",
                    status_code=response.status_code,
                    elapsed_seconds=elapsed,
                )

            answer = payload.get("answer")
            if answer is None:
                return ApiResult(
                    ok=False,
                    error="The backend response does not contain an 'answer' field.",
                    status_code=response.status_code,
                    elapsed_seconds=elapsed,
                    raw=payload,
                )

            return ApiResult(
                ok=True,
                answer=str(answer),
                sources=self._normalize_sources(payload.get("sources")),
                status_code=response.status_code,
                elapsed_seconds=elapsed,
                raw=payload,
            )

        except ConnectionError:
            return ApiResult(
                ok=False,
                error="Cannot connect to FastAPI. Check that the backend is running.",
                elapsed_seconds=time.perf_counter() - started,
            )
        except Timeout:
            return ApiResult(
                ok=False,
                error="The request timed out. The local LLM may still be generating.",
                elapsed_seconds=time.perf_counter() - started,
            )
        except HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else None
            detail = ""
            if exc.response is not None:
                try:
                    detail = exc.response.text[:500]
                except Exception:
                    detail = ""
            return ApiResult(
                ok=False,
                error=f"Backend HTTP error {status}: {detail or str(exc)}",
                status_code=status,
                elapsed_seconds=time.perf_counter() - started,
            )
        except ValueError:
            return ApiResult(
                ok=False,
                error="The backend returned invalid JSON.",
                elapsed_seconds=time.perf_counter() - started,
            )
        except RequestException as exc:
            return ApiResult(
                ok=False,
                error=f"Request failed: {exc}",
                elapsed_seconds=time.perf_counter() - started,
            )


def get_api_client() -> AcademicApiClient:
    """Factory used by the Streamlit frontend."""
    return AcademicApiClient()
