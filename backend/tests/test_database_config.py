"""Tests for PostgreSQL and database URL configuration."""

from pathlib import Path

import pytest
from config.database import build_database_config, parse_database_url


def test_parse_postgres_database_url():
    cfg = parse_database_url(
        "postgresql://alice:s3cr3t@db.internal:5433/skillsync_prod?sslmode=require"
    )
    assert cfg["ENGINE"] == "django.db.backends.postgresql"
    assert cfg["NAME"] == "skillsync_prod"
    assert cfg["USER"] == "alice"
    assert cfg["PASSWORD"] == "s3cr3t"
    assert cfg["HOST"] == "db.internal"
    assert cfg["PORT"] == "5433"
    assert cfg["CONN_HEALTH_CHECKS"] is True
    assert cfg["ATOMIC_REQUESTS"] is True
    assert cfg["OPTIONS"] == {"sslmode": "require"}


def test_build_database_config_discrete_postgres(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("DATABASE_ENGINE", "postgresql")
    monkeypatch.setenv("POSTGRES_DB", "workforce_db")
    monkeypatch.setenv("POSTGRES_USER", "wf_admin")
    monkeypatch.setenv("POSTGRES_HOST", "pg-primary")
    monkeypatch.setenv("POSTGRES_PORT", "5432")

    db = build_database_config(Path("/tmp"))["default"]
    assert db["ENGINE"] == "django.db.backends.postgresql"
    assert db["NAME"] == "workforce_db"
    assert db["USER"] == "wf_admin"
    assert db["HOST"] == "pg-primary"


def test_unsupported_scheme_raises():
    with pytest.raises(ValueError, match="Unsupported database scheme"):
        parse_database_url("mysql://user:pass@localhost/db")
