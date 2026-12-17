"""Smoke tests for Django backend configuration and health endpoint."""

import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_health_endpoint_returns_ok(client):
    url = reverse("health-check")
    response = client.get(url)
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["service"] == "skillsync-ai-backend"
    assert "timestamp" in payload
