"""Verified database restore utility with SHA-256 manifest checking and dry-run mode."""

from __future__ import annotations

import argparse
import gzip
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from scripts.backup_db import compute_sha256


def verify_backup_integrity(manifest_path: Path) -> Path:
    """Validate SHA-256 checksum of a backup artifact against its manifest."""
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    artifact_path = manifest_path.parent / manifest["artifact"]
    if not artifact_path.exists():
        raise FileNotFoundError(f"Backup artifact missing: {artifact_path}")
    actual_sha = compute_sha256(artifact_path)
    if actual_sha != manifest["sha256"]:
        raise ValueError(
            f"Checksum mismatch for {artifact_path.name}: expected {manifest['sha256']}, got {actual_sha}"
        )
    return artifact_path


def restore_backup(manifest_path: Path, dry_run: bool = False) -> dict:
    """Verify backup integrity and optionally load serialized fixtures into Django DB."""
    artifact_path = verify_backup_integrity(manifest_path)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    mode = manifest.get("mode", "django_dumpdata")

    if dry_run:
        return {"status": "verified_dry_run", "mode": mode, "artifact": artifact_path.name}

    if mode == "django_dumpdata":
        backend_dir = Path(__file__).resolve().parents[1] / "backend"
        with gzip.open(artifact_path, "rb") as gz:
            payload = gz.read()
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
            tmp.write(payload)
            tmp_path = Path(tmp.name)
        try:
            subprocess.check_call(
                [sys.executable, str(backend_dir / "manage.py"), "loaddata", str(tmp_path)],
                cwd=str(backend_dir),
            )
        finally:
            tmp_path.unlink(missing_ok=True)
        return {"status": "restored", "mode": mode, "artifact": artifact_path.name}

    raise RuntimeError(
        "pg_dump SQL archives must be restored with psql directly in maintenance mode."
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify and restore SkillSync AI backup.")
    parser.add_argument("--manifest", required=True, help="Path to *.manifest.json")
    parser.add_argument("--dry-run", action="store_true", help="Verify checksum without restoring.")
    args = parser.parse_args()
    result = restore_backup(Path(args.manifest), dry_run=args.dry_run)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
