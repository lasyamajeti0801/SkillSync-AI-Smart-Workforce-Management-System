"""Security validators for uploaded PDF and DOCX resume files."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path

ALLOWED_RESUME_EXTENSIONS = {".pdf", ".docx"}
MAX_RESUME_BYTES = 10 * 1024 * 1024  # 10 MB


def sanitize_filename(raw_name: str) -> str:
    """Strip directory traversal components and normalize filename safely."""
    base = Path(raw_name or "resume").name
    cleaned = "".join(ch for ch in base if ch.isalnum() or ch in ("-", "_", "."))
    return cleaned[:120] or "resume"


def validate_resume_file(uploaded_file) -> tuple[str, str, bytes, str]:
    """Validate extension, byte limit, and magic header; return (safe_name, ext, raw_bytes, sha256)."""
    if not uploaded_file:
        raise ValueError("No resume file was provided.")

    safe_name = sanitize_filename(getattr(uploaded_file, "name", "resume"))
    _, ext = os.path.splitext(safe_name.lower())
    if ext not in ALLOWED_RESUME_EXTENSIONS:
        raise ValueError("Only .pdf and .docx resume files are allowed.")

    if uploaded_file.size > MAX_RESUME_BYTES:
        raise ValueError("Resume file size exceeds the 10 MB maximum limit.")

    raw_bytes = uploaded_file.read()
    uploaded_file.seek(0)

    if ext == ".pdf" and not raw_bytes.startswith(b"%PDF-"):
        raise ValueError("File signature does not match a valid PDF document.")
    if ext == ".docx" and not raw_bytes.startswith(b"PK\x03\x04"):
        raise ValueError("File signature does not match a valid DOCX archive.")

    sha256_hex = hashlib.sha256(raw_bytes).hexdigest()
    return safe_name, ext.lstrip("."), raw_bytes, sha256_hex
