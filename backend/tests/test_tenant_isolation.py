"""Tests for multi-tenant isolation middleware, header spoofing protection, and tenant context."""

import pytest
from apps.accounts.models import UserRole
from apps.organizations.models import Branch, Organization
from apps.organizations.tenant import get_current_organization_id, tenant_context
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_cross_tenant_object_access_is_blocked():
    org_a = Organization.objects.create(name="Alpha Corp", contact_email="a@alpha.test")
    org_b = Organization.objects.create(name="Beta Corp", contact_email="b@beta.test")
    branch_b = Branch.objects.create(organization=org_b, name="Beta HQ", code="BHQ")

    user_a = User.objects.create_user(
        email="admin@alpha.test",
        password="Password123!",
        role=UserRole.ORG_ADMIN,
        organization=org_a,
    )
    client = APIClient()
    client.force_authenticate(user=user_a)

    detail_resp = client.get(reverse("branch-detail", args=[branch_b.id]))
    assert detail_resp.status_code == 404

    spoof_resp = client.get(reverse("branch-list"), HTTP_X_ORGANIZATION_ID=str(org_b.id))
    assert spoof_resp.status_code == 403


@pytest.mark.django_db
def test_tenant_context_restores_previous_value():
    org_a = Organization.objects.create(name="Tenant One", contact_email="t1@test.io")
    assert get_current_organization_id() is None
    with tenant_context(org_a.id):
        assert get_current_organization_id() == str(org_a.id)
    assert get_current_organization_id() is None
