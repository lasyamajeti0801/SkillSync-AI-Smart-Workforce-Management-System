"""PostgreSQL and test database configuration builder."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urlparse


def parse_database_url(database_url: str) -> dict[str, Any]:
    """Parse a PostgreSQL or SQLite connection URL into a Django DATABASES dict."""
    parsed = urlparse(database_url)
    scheme = parsed.scheme.lower()

    if scheme in ("postgres", "postgresql", "postgresql+psycopg2"):
        query = parse_qs(parsed.query)
        options: dict[str, Any] = {}
        if "sslmode" in query and query["sslmode"]:
            options["sslmode"] = query["sslmode"][0]

        config: dict[str, Any] = {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": unquote(parsed.path.lstrip("/")) or "skillsync",
            "USER": unquote(parsed.username or "skillsync"),
            "PASSWORD": unquote(parsed.password or ""),
            "HOST": parsed.hostname or "localhost",
            "PORT": str(parsed.port or 5432),
            "CONN_MAX_AGE": int(os.environ.get("DB_CONN_MAX_AGE", "60")),
            "CONN_HEALTH_CHECKS": True,
            "ATOMIC_REQUESTS": True,
        }
        if options:
            config["OPTIONS"] = options
        return config

    if scheme == "sqlite":
        db_path = unquote(parsed.path)
        if db_path.startswith("/") and len(db_path) > 2 and db_path[2] == ":":
            db_path = db_path[1:]
        return {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": db_path or ":memory:",
        }

    raise ValueError(f"Unsupported database scheme: {scheme}")


def build_database_config(base_dir: Path) -> dict[str, dict[str, Any]]:
    """Build Django DATABASES configuration from environment variables."""
    database_url = os.environ.get("DATABASE_URL", "").strip()
    if database_url:
        return {"default": parse_database_url(database_url)}

    engine = os.environ.get("DATABASE_ENGINE", "sqlite").lower()
    if engine in ("postgres", "postgresql"):
        pg_config: dict[str, Any] = {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ.get("POSTGRES_DB", "skillsync_db"),
            "USER": os.environ.get("POSTGRES_USER", "skillsync"),
            "PASSWORD": os.environ.get("POSTGRES_PASSWORD", "skillsync_dev_password"),
            "HOST": os.environ.get("POSTGRES_HOST", "localhost"),
            "PORT": os.environ.get("POSTGRES_PORT", "5432"),
            "CONN_MAX_AGE": int(os.environ.get("DB_CONN_MAX_AGE", "60")),
            "CONN_HEALTH_CHECKS": True,
            "ATOMIC_REQUESTS": True,
        }
        ssl_mode = os.environ.get("POSTGRES_SSLMODE", "").strip()
        if ssl_mode:
            pg_config["OPTIONS"] = {"sslmode": ssl_mode}
        return {"default": pg_config}

    return {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": str(base_dir / "db.sqlite3"),
        }
    }
