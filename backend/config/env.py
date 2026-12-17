"""Typed environment variable loader and production safety validator."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv


def load_project_env(project_root: Path) -> None:
    """Load .env from the project root if present without overriding shell vars."""
    env_file = project_root / ".env"
    if env_file.exists():
        load_dotenv(dotenv_path=env_file, override=False)


def get_bool(name: str, default: bool = False) -> bool:
    """Parse boolean environment flags safely."""
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


def get_int(name: str, default: int) -> int:
    """Parse integer environment values with a clear error on invalid input."""
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    try:
        return int(raw.strip())
    except ValueError as exc:
        raise ValueError(f"Environment variable {name} must be an integer, got {raw!r}") from exc


def get_list(name: str, default: list[str] | None = None) -> list[str]:
    """Parse comma-separated environment lists into trimmed non-empty strings."""
    raw = os.environ.get(name)
    if raw is None:
        return list(default or [])
    return [item.strip() for item in raw.split(",") if item.strip()]


def validate_production_env() -> list[str]:
    """Validate mandatory security settings when DJANGO_ENV=production."""
    errors: list[str] = []
    if os.environ.get("DJANGO_ENV", "development").lower() != "production":
        return errors

    secret = os.environ.get("DJANGO_SECRET_KEY", "")
    if len(secret) < 32 or "dev-insecure" in secret or "replace-with" in secret:
        errors.append("DJANGO_SECRET_KEY must be at least 32 chars and non-default in production.")
    if get_bool("DJANGO_DEBUG", False):
        errors.append("DJANGO_DEBUG must be false in production.")
    if not get_list("DJANGO_ALLOWED_HOSTS"):
        errors.append("DJANGO_ALLOWED_HOSTS must not be empty in production.")
    return errors
