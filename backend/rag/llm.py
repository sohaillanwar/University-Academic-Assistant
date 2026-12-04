"""Local Ollama language-model wrapper."""
from __future__ import annotations

from langchain_ollama import ChatOllama

from backend.config import (
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
    OLLAMA_NUM_PREDICT,
    OLLAMA_TEMPERATURE,
    OLLAMA_TIMEOUT_SECONDS,
)
from backend.utils.logging_config import get_logger

logger = get_logger(__name__)


class LocalLLM:
    """Generate grounded answers using the configured local Ollama model."""

    def __init__(self) -> None:
        self.model_name = OLLAMA_MODEL
        self.llm = ChatOllama(
            model=OLLAMA_MODEL,
            base_url=OLLAMA_BASE_URL,
            temperature=OLLAMA_TEMPERATURE,
            num_predict=OLLAMA_NUM_PREDICT,
            client_kwargs={"timeout": OLLAMA_TIMEOUT_SECONDS},
        )

    def generate(self, prompt: str) -> str:
        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")
        logger.debug("Invoking local model %s", self.model_name)
        response = self.llm.invoke(prompt)
        content = getattr(response, "content", "")
        if not isinstance(content, str):
            content = str(content)
        return content.strip()

    def health_check(self) -> dict[str, str]:
        """Report configured model identity; API connectivity is checked separately."""
        return {"provider": "ollama", "model": self.model_name}
