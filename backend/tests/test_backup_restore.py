"""Tests for database backup archive creation, SHA-256 verification, and tamper detection."""

from pathlib import Path

import pytest

from scripts.backup_db import create_backup
from scripts.restore_db import restore_backup, verify_backup_integrity


@pytest.mark.django_db
def test_backup_creation_manifest_verification_and_tamper_detection(tmp_path):
    summary = create_backup(output_dir=tmp_path)
    manifest_path = Path(summary["manifest_path"])
    artifact_path = Path(summary["artifact_path"])

    assert manifest_path.exists()
    assert artifact_path.exists()
    assert summary["size_bytes"] > 0

    dry = restore_backup(manifest_path, dry_run=True)
    assert dry["status"] == "verified_dry_run"

    # Corrupt artifact and confirm SHA-256 tamper protection rejects restore
    artifact_path.write_bytes(b"corrupted-archive")
    with pytest.raises(ValueError, match="Checksum mismatch"):
        verify_backup_integrity(manifest_path)
