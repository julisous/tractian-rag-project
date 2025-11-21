from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional

from docling.document_converter import DocumentConverter

logger = logging.getLogger(__name__)


class DocumentExtractionError(RuntimeError):
    """Raised when Docling fails to extract the text from a PDF."""


class DoclingExtractor:
    """Light-weight wrapper around Docling's converter."""

    def __init__(self) -> None:
        self._converter = DocumentConverter()

    def extract_text(self, pdf_path: Path) -> str:
        """Extract markdown-like text from a PDF and normalize whitespace."""
        try:
            docling_document = self._converter.convert(str(pdf_path))
        except Exception as exc:  # pragma: no cover - Docling handles internals
            logger.exception("Docling failed to convert %s", pdf_path)
            raise DocumentExtractionError(str(exc)) from exc

        raw_text = self._export_text(docling_document)
        normalized = raw_text.strip()
        if not normalized:
            raise DocumentExtractionError(
                f"No textual content detected inside {pdf_path.name}."
            )
        return normalized

    def _export_text(self, docling_document: object) -> str:
        exporters = [
            "export_to_markdown",
            "export_to_text",
            "export_to_plain_text",
            "plain_text",
            "text",
        ]
        document = getattr(docling_document, "document", docling_document)
        for method_name in exporters:
            exporter = getattr(document, method_name, None)
            if exporter is None:
                continue
            value = exporter() if callable(exporter) else exporter
            if isinstance(value, str) and value.strip():
                return value
        raise DocumentExtractionError("Docling was unable to export textual content.")


def get_docling_extractor(cache: Optional[DoclingExtractor] = None) -> DoclingExtractor:
    """Factory with simple caching so dependency injection is easy."""
    return cache or DoclingExtractor()
