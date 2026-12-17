"""API tests for AI model evaluation runner and version registry."""

import pytest
from apps.accounts.models import User, UserRole
from apps.analytics.models import AIModelVersion
from apps.organizations.models import Organization
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_ai_model_versioning_runs_evaluation_and_persists_records():
    org = Organization.objects.create(name="VerOrg", slug="verorg")
    admin = User.objects.create_user(
        email="admin@ver.org",
        password="Password123!",
        first_name="Org",
        last_name="Admin",
        role=UserRole.ORG_ADMIN,
        organization=org,
    )
    client = APIClient()
    client.force_authenticate(user=admin)

    post_resp = client.post(
        "/api/v1/analytics/model-versions/", {"version_tag": "v1.0.0"}, format="json"
    )
    assert post_resp.status_code == 201
    assert len(post_resp.data["versions"]) == 4
    assert AIModelVersion.objects.filter(organization=org).count() == 4

    get_resp = client.get("/api/v1/analytics/model-versions/")
    assert get_resp.status_code == 200
    assert len(get_resp.data["versions"]) == 4
