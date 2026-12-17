"""Tests for JWT login, current user endpoint, and logout token blacklisting."""

import pytest
from apps.accounts.models import UserRole, UserSession
from apps.organizations.models import Organization
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_jwt_login_me_and_logout_flow():
    org = Organization.objects.create(name="SkillSync Demo", contact_email="ops@demo.io")
    User.objects.create_user(
        email="hr@demo.io",
        password="StrongPassword123!",
        first_name="Neha",
        last_name="Verma",
        role=UserRole.HR_MANAGER,
        organization=org,
        is_verified=True,
    )

    client = APIClient()
    login_resp = client.post(
        reverse("auth-login"),
        {"email": "HR@demo.io", "password": "StrongPassword123!"},
        format="json",
    )
    assert login_resp.status_code == 200
    data = login_resp.json()
    assert "access" in data and "refresh" in data
    assert data["user"]["role"] == UserRole.HR_MANAGER
    assert UserSession.objects.filter(user__email="hr@demo.io", is_revoked=False).count() == 1

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {data['access']}")
    me_resp = client.get(reverse("auth-me"))
    assert me_resp.status_code == 200
    assert me_resp.json()["organization_name"] == "SkillSync Demo"

    logout_resp = client.post(
        reverse("auth-logout"),
        {"refresh": data["refresh"]},
        format="json",
    )
    assert logout_resp.status_code == 200
    assert UserSession.objects.filter(user__email="hr@demo.io", is_revoked=True).count() == 1
