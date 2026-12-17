"""Tests for DOCX resume extraction and unified PDF/DOCX text dispatcher."""

import io

import pytest
from docx import Document

from ai_engine.resume_parser.docx_extractor import (
    extract_resume_text,
    extract_text_from_docx_bytes,
)


def _build_sample_docx() -> bytes:
    doc = Document()
    doc.add_heading("Priya Nair", level=1)
    doc.add_paragraph("Lead Data Engineer with 6 years experience.")
    table = doc.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "Technical Skills"
    table.rows[0].cells[1].text = "Python, PostgreSQL, Airflow, Docker"
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def test_extract_text_from_docx_paragraphs_and_tables():
    docx_bytes = _build_sample_docx()
    result = extract_text_from_docx_bytes(docx_bytes)
    assert result.paragraph_count >= 2
    assert result.table_count == 1
    assert "Priya Nair" in result.text
    assert "PostgreSQL" in result.text

    dispatched = extract_resume_text("resume.docx", docx_bytes)
    assert "Airflow" in dispatched


def test_extract_docx_rejects_invalid_bytes():
    with pytest.raises(ValueError, match="Invalid DOCX stream"):
        extract_text_from_docx_bytes(b"corrupted")
