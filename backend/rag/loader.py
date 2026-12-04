"""PDF ingestion with per-page text and reliable source metadata."""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import fitz

from backend.config import DATA_DIR
from backend.utils.logging_config import get_logger
from backend.utils.text import normalize_text

logger = get_logger(__name__)


class PDFLoader:
    """Load PDFs as one document record per page.

    Page-level records let the splitter preserve accurate page references.
    """

    def __init__(self, folder_path: str | Path = DATA_DIR) -> None:
        self.folder_path = Path(folder_path).expanduser().resolve()
        if not self.folder_path.exists():
            raise FileNotFoundError(f"Folder not found: {self.folder_path}")
        if not self.folder_path.is_dir():
            raise NotADirectoryError(str(self.folder_path))

    @staticmethod
    def _file_hash(path: Path) -> str:
        digest = hashlib.sha256()
        with path.open("rb") as file_handle:
            for block in iter(lambda: file_handle.read(1024 * 1024), b""):
                digest.update(block)
        return digest.hexdigest()

    def _category_for(self, pdf_path: Path) -> str:
        try:
            relative = pdf_path.relative_to(self.folder_path)
        except ValueError:
            return "general"
        return relative.parts[0] if len(relative.parts) > 1 else "general"

    def _load_one(self, pdf_path: Path) -> list[dict[str, Any]]:
        page_records: list[dict[str, Any]] = []
        file_hash = self._file_hash(pdf_path)
        category = self._category_for(pdf_path)

        with fitz.open(pdf_path) as pdf:
            if pdf.is_encrypted:
                if not pdf.authenticate(""):
                    raise ValueError("Encrypted PDF requires a password.")
            page_count = len(pdf)
            for page_index, page in enumerate(pdf):
                text = normalize_text(page.get_text("text"))
                if not text:
                    logger.warning(
                        "No extractable text on page %s of %s",
                        page_index + 1,
                        pdf_path.name,
                    )
                    continue
                page_records.append(
                    {
                        "filename": pdf_path.name,
                        "filepath": str(pdf_path),
                        "category": category,
                        "page": page_index + 1,
                        "pages": page_count,
                        "file_hash": file_hash,
                        "text": text,
                    }
                )
        return page_records

    def load_documents(self) -> list[dict[str, Any]]:
        pdf_files = sorted(
            path for path in self.folder_path.rglob("*")
            if path.is_file() and path.suffix.lower() == ".pdf"
        )
        logger.info("Found %d PDF files under %s", len(pdf_files), self.folder_path)

        records: list[dict[str, Any]] = []
        failures = 0
        for pdf_path in pdf_files:
            try:
                pages = self._load_one(pdf_path)
                records.extend(pages)
                logger.info(
                    "Loaded %s: %d text pages",
                    pdf_path.name,
                    len(pages),
                )
            except Exception:
                failures += 1
                logger.exception("Could not load PDF: %s", pdf_path)

        logger.info(
            "PDF extraction finished: %d page records, %d failed files",
            len(records),
            failures,
        )
        return records
