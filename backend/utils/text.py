"""Text normalization and metadata helpers."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any


def normalize_text(value: str) -> str:
    """Normalize extracted PDF text without flattening paragraph boundaries."""
    value = value.replace("\x00", " ")
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    value = re.sub(r"[ \t]+", " ", value)
    value = re.sub(r"\n{3,}", "\n\n", value)
    return value.strip()


def safe_filename(value: str) -> str:
    """Return a basename safe for display and storage metadata."""
    return Path(value).name.replace("\x00", "").strip()


def metadata_value(value: Any, default: str = "unknown") -> str:
    if value is None:
        return default
    cleaned = str(value).strip()
    return cleaned if cleaned else default


def truncate_text(value: str, limit: int) -> str:
    if limit <= 0:
        return ""
    if len(value) <= limit:
        return value
    return value[:limit].rsplit(" ", 1)[0] + " …"
