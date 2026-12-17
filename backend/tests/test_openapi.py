"""Tests for OpenAPI schema generation and Swagger/ReDoc documentation routes."""

import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_openapi_schema_and_docs_endpoints(client):
    schema_resp = client.get(reverse("api-schema"), HTTP_ACCEPT="application/json")
    assert schema_resp.status_code == 200
    assert "SkillSync AI" in schema_resp.content.decode("utf-8")

    docs_resp = client.get(reverse("api-docs"))
    assert docs_resp.status_code == 200
    assert "swagger-ui" in docs_resp.content.decode("utf-8").lower()

    redoc_resp = client.get(reverse("api-redoc"))
    assert redoc_resp.status_code == 200
    assert "redoc" in redoc_resp.content.decode("utf-8").lower()
