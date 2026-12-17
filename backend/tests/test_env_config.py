"""Tests for typed environment variable parsing and production validation."""

import pytest
from config.env import get_bool, get_int, get_list, validate_production_env


def test_env_parsers(monkeypatch):
    monkeypatch.setenv("FLAG_TRUE", "yes")
    monkeypatch.setenv("FLAG_FALSE", "0")
    monkeypatch.setenv("PORT_NUM", "8080")
    monkeypatch.setenv("HOSTS", "api.skillsync.ai, app.skillsync.ai , ")

    assert get_bool("FLAG_TRUE") is True
    assert get_bool("FLAG_FALSE") is False
    assert get_int("PORT_NUM", 8000) == 8080
    assert get_list("HOSTS") == ["api.skillsync.ai", "app.skillsync.ai"]


def test_invalid_int_raises(monkeypatch):
    monkeypatch.setenv("BAD_INT", "not-a-number")
    with pytest.raises(ValueError, match="must be an integer"):
        get_int("BAD_INT", 10)


def test_production_env_validation(monkeypatch):
    monkeypatch.setenv("DJANGO_ENV", "production")
    monkeypatch.setenv("DJANGO_SECRET_KEY", "short")
    monkeypatch.setenv("DJANGO_DEBUG", "true")
    monkeypatch.setenv("DJANGO_ALLOWED_HOSTS", "")
    errors = validate_production_env()
    assert len(errors) == 3

    monkeypatch.setenv("DJANGO_SECRET_KEY", "a-very-secure-production-key-that-exceeds-32-chars")
    monkeypatch.setenv("DJANGO_DEBUG", "false")
    monkeypatch.setenv("DJANGO_ALLOWED_HOSTS", "skillsync.example.com")
    assert validate_production_env() == []
