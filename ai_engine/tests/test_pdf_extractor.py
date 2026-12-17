"""Tests for PDF resume extraction using generated ReportLab PDF documents."""

import io

import pytest
from reportlab.pdfgen import canvas

from ai_engine.resume_parser.pdf_extractor import extract_text_from_pdf_bytes


def _build_sample_pdf(lines: list[str]) -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    y = 780
    for line in lines:
        c.drawString(50, y, line)
        y -= 20
    c.showPage()
    c.save()
    return buf.getvalue()


def test_extract_text_from_valid_pdf():
    pdf_bytes = _build_sample_pdf(
        [
            "Alex Rivera - Senior ML Engineer",
            "Skills: Python, PyTorch, Docker, Kubernetes",
            "Education: M.Sc. Computer Science",
        ]
    )
    result = extract_text_from_pdf_bytes(pdf_bytes)
    assert result.page_count == 1
    assert "Alex Rivera" in result.text
    assert "PyTorch" in result.text
    assert result.warnings == []


def test_extract_text_rejects_invalid_pdf_header():
    with pytest.raises(ValueError, match="Invalid PDF stream"):
        extract_text_from_pdf_bytes(b"plain text disguised as pdf")
