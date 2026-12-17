"""Tests for multi-tenant organization registration, branches, and settings."""

import pytest
from apps.accounts.models import UserRole
from apps.organizations.models import Branch, Organization
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_organization_registration_creates_org_hq_settings_and_admin():
    client = APIClient()
    payload = {
        "organization_name": "Acme Robotics",
        "industry": "Robotics",
        "country": "USA",
        "admin_email": "admin@acmerobotics.io",
        "admin_password": "SecurePassword123!",
        "admin_first_name": "Maya",
        "admin_last_name": "Lin",
    }
    resp = client.post(reverse("org-register"), payload, format="json")
    assert resp.status_code == 201
    data = resp.json()
    assert data["organization"]["slug"] == "acme-robotics"
    assert data["admin_user"]["role"] == UserRole.ORG_ADMIN

    org = Organization.objects.get(slug="acme-robotics")
    assert org.branches.filter(code="HQ", is_headquarters=True).exists()
    assert hasattr(org, "settings")
    admin_user = User.objects.get(email="admin@acmerobotics.io")
    assert admin_user.organization_id == org.id


@pytest.mark.django_db
def test_branch_crud_is_scoped_to_authenticated_tenant():
    org_a = Organization.objects.create(name="Org A", contact_email="a@orga.com")
    org_b = Organization.objects.create(name="Org B", contact_email="b@orgb.com")
    Branch.objects.create(organization=org_b, name="Org B Remote", code="REM")

    user_a = User.objects.create_user(
        email="admin@orga.com",
        password="Password123!",
        role=UserRole.ORG_ADMIN,
        organization=org_a,
    )
    client = APIClient()
    client.force_authenticate(user=user_a)

    create_resp = client.post(
        reverse("branch-list"),
        {"name": "Austin Hub", "code": "AUS", "city": "Austin", "country": "USA"},
        format="json",
    )
    assert create_resp.status_code == 201

    list_resp = client.get(reverse("branch-list"))
    assert list_resp.status_code == 200
    codes = [item["code"] for item in list_resp.json()["results"]]
    assert "AUS" in codes
    assert "REM" not in codes
