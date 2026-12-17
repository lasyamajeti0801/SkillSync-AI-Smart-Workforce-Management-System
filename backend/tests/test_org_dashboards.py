"""Tests for Super Admin and Organization Admin dashboard endpoints."""

import pytest
from apps.accounts.models import UserRole
from apps.organizations.models import Branch, Organization, SubscriptionPlan
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_org_admin_and_super_admin_dashboards():
    org = Organization.objects.create(name="Horizon AI", contact_email="ops@horizon.ai")
    Branch.objects.create(organization=org, name="HQ", code="HQ", is_headquarters=True)
    org_admin = User.objects.create_user(
        email="orgadmin@horizon.ai",
        password="Password123!",
        role=UserRole.ORG_ADMIN,
        organization=org,
    )
    super_admin = User.objects.create_superuser(
        email="super@skillsync.ai",
        password="Password123!",
        first_name="Super",
        last_name="Admin",
    )

    client = APIClient()
    client.force_authenticate(user=org_admin)
    org_resp = client.get(reverse("org-overview"))
    assert org_resp.status_code == 200
    assert org_resp.json()["metrics"]["branches_count"] == 1
    assert client.get(reverse("platform-overview")).status_code == 403

    client.force_authenticate(user=super_admin)
    plat_resp = client.get(reverse("platform-overview"))
    assert plat_resp.status_code == 200
    assert plat_resp.json()["total_organizations"] == 1

    patch_resp = client.patch(
        reverse("platform-org-manage", args=[org.id]),
        {"subscription_plan": SubscriptionPlan.ENTERPRISE},
        format="json",
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["subscription_plan"] == SubscriptionPlan.ENTERPRISE
