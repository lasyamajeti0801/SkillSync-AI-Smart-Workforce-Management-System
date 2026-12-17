"""Database backup utility supporting Django dumpdata JSON, SQLite snapshots, and SHA-256 manifests."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path


def compute_sha256(file_path: Path) -> str:
    digest = hashlib.sha256()
    with file_path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def create_backup(output_dir: Path, database_url: str | None = None) -> dict:
    """Create a compressed backup artifact and SHA-256 verification manifest."""
    output_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    db_url = (database_url or os.environ.get("DATABASE_URL") or "").strip()

    if db_url.startswith("postgres") and shutil.which("pg_dump"):  # pragma: no cover
        artifact = output_dir / f"skillsync_pg_{ts}.sql.gz"
        proc = subprocess.run(
            ["pg_dump", "--no-owner", "--no-acl", db_url],
            capture_output=True,
            check=True,
        )
        with gzip.open(artifact, "wb") as gz:
            gz.write(proc.stdout)
        mode = "pg_dump"
    else:
        backend_dir = Path(__file__).resolve().parents[1] / "backend"
        artifact = output_dir / f"skillsync_dump_{ts}.json.gz"
        raw_bytes: bytes
        try:
            from django.conf import settings as dj_settings
            from django.core.management import call_command
        except ImportError:  # pragma: no cover
            dj_settings = None
            call_command = None

        if dj_settings is not None and dj_settings.configured and call_command is not None:
            buf = io.StringIO()
            call_command(
                "dumpdata",
                "--natural-foreign",
                "--natural-primary",
                exclude=["contenttypes", "auth.permission"],
                stdout=buf,
            )
            raw_bytes = buf.getvalue().encode("utf-8")
        else:
            raw_bytes = subprocess.check_output(
                [
                    sys.executable,
                    str(backend_dir / "manage.py"),
                    "dumpdata",
                    "--natural-foreign",
                    "--natural-primary",
                    "--exclude",
                    "contenttypes",
                    "--exclude",
                    "auth.permission",
                ],
                cwd=str(backend_dir),
            )
        with gzip.open(artifact, "wb") as gz:
            gz.write(raw_bytes)
        mode = "django_dumpdata"

    checksum = compute_sha256(artifact)
    manifest = {
        "created_at_utc": ts,
        "mode": mode,
        "artifact": artifact.name,
        "size_bytes": artifact.stat().st_size,
        "sha256": checksum,
    }
    manifest_path = output_dir / f"{artifact.stem}.manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return {**manifest, "artifact_path": str(artifact), "manifest_path": str(manifest_path)}


def main() -> int:
    parser = argparse.ArgumentParser(description="Create verified SkillSync AI database backup.")
    parser.add_argument("--output-dir", default="backups", help="Directory to store backups.")
    parser.add_argument("--database-url", default=None, help="Optional PostgreSQL connection URI.")
    args = parser.parse_args()
    result = create_backup(Path(args.output_dir), database_url=args.database_url)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
