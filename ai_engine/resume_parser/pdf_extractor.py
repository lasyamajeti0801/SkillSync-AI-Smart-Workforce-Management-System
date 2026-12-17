"""PDF resume text extraction using pypdf with clean line normalization."""

from __future__ import annotations

import io
import re
from dataclasses import dataclass

from pypdf import PdfReader


@dataclass(frozen=True)
class PdfExtractionResult:
    """Extracted text and metadata from a PDF resume."""

    text: str
    page_count: int
    warnings: list[str]


def normalize_extracted_text(raw_text: str) -> str:
    """Normalize line endings, repeated spaces, and blank lines."""
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in raw_text.splitlines()]
    cleaned_lines = [line for line in lines if line]
    return "\n".join(cleaned_lines)


def extract_text_from_pdf_bytes(raw_bytes: bytes) -> PdfExtractionResult:
    """Extract normalized plain text from PDF bytes."""
    if not raw_bytes or not raw_bytes.startswith(b"%PDF-"):
        raise ValueError("Invalid PDF stream: missing %PDF- header.")

    warnings: list[str] = []
    reader = PdfReader(io.BytesIO(raw_bytes))
    pages_text: list[str] = []
    for idx, page in enumerate(reader.pages):
        extracted = page.extract_text() or ""
        if not extracted.strip():
            warnings.append(f"Page {idx + 1} yielded no extractable text (possibly scanned image).")
        else:
            pages_text.append(extracted)

    combined = normalize_extracted_text("\n".join(pages_text))
    return PdfExtractionResult(
        text=combined,
        page_count=len(reader.pages),
        warnings=warnings,
    )
