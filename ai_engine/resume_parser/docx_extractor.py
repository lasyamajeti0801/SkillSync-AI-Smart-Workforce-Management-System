"""DOCX resume text extraction using python-docx and unified format dispatcher."""

from __future__ import annotations

import io
from dataclasses import dataclass

from docx import Document

from .pdf_extractor import extract_text_from_pdf_bytes, normalize_extracted_text


@dataclass(frozen=True)
class DocxExtractionResult:
    """Extracted text and structural metadata from a DOCX resume."""

    text: str
    paragraph_count: int
    table_count: int


def extract_text_from_docx_bytes(raw_bytes: bytes) -> DocxExtractionResult:
    """Extract normalized paragraphs and table cells from DOCX bytes."""
    if not raw_bytes or not raw_bytes.startswith(b"PK\x03\x04"):
        raise ValueError("Invalid DOCX stream: missing ZIP archive signature.")

    doc = Document(io.BytesIO(raw_bytes))
    chunks: list[str] = [p.text for p in doc.paragraphs if p.text and p.text.strip()]

    for table in doc.tables:
        for row in table.rows:
            row_cells = [cell.text.strip() for cell in row.cells if cell.text and cell.text.strip()]
            if row_cells:
                chunks.append(" | ".join(row_cells))

    return DocxExtractionResult(
        text=normalize_extracted_text("\n".join(chunks)),
        paragraph_count=len(doc.paragraphs),
        table_count=len(doc.tables),
    )


def extract_resume_text(filename: str, raw_bytes: bytes) -> str:
    """Dispatch resume text extraction by filename extension (.pdf or .docx)."""
    lower = filename.lower()
    if lower.endswith(".pdf"):
        return extract_text_from_pdf_bytes(raw_bytes).text
    if lower.endswith(".docx"):
        return extract_text_from_docx_bytes(raw_bytes).text
    raise ValueError("Unsupported resume format. Expected .pdf or .docx.")
