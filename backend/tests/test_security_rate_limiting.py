"""Security tests for API rate limiting, HTTP hardening headers, and burst audit logging."""

import pytest
from apps.audit.models import AuditEventType, AuditLog
from django.core.cache import cache
from rest_framework.test import APIClient
from rest_framework.throttling import ScopedRateThrottle


@pytest.mark.django_db
def test_auth_burst_rate_limit_enforces_429_and_hardening_headers(monkeypatch):
    cache.clear()
    client = APIClient()

    health = client.get("/api/v1/health/")
    assert health.status_code == 200
    assert health["X-Content-Type-Options"] == "nosniff"
    assert health["X-Frame-Options"] == "DENY"

    monkeypatch.setitem(ScopedRateThrottle.THROTTLE_RATES, "auth_burst", "2/minute")
    for _ in range(2):
        resp = client.post(
            "/api/v1/auth/password-reset/request/",
            {"email": "nonexistent@skillsync.ai"},
            format="json",
        )
        assert resp.status_code == 200

    throttled = client.post(
        "/api/v1/auth/password-reset/request/",
        {"email": "nonexistent@skillsync.ai"},
        format="json",
    )
    assert throttled.status_code == 429
    assert AuditLog.objects.filter(
        event_type=AuditEventType.SECURITY_EVENT, status_code=429
    ).exists()
    cache.clear()
