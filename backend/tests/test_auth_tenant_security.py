"""Comprehensive authentication, RBAC, and tenant isolation security tests."""

import pytest
from apps.accounts.models import UserRole
from apps.organizations.models import Branch, Organization
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_unauthenticated_and_tampered_jwt_rejected():
    client = APIClient()
    assert client.get(reverse("auth-me")).status_code == 401
    assert client.get(reverse("branch-list")).status_code == 401
    assert client.get(reverse("org-overview")).status_code == 401

    client.credentials(HTTP_AUTHORIZATION="Bearer eyJhbGciOiJIUzI1NiJ9.tampered.sig")
    assert client.get(reverse("auth-me")).status_code == 401


@pytest.mark.django_db
def test_suspended_organization_denies_tenant_scoped_operations():
    org = Organization.objects.create(
        name="Suspended Co",
        contact_email="ops@suspended.io",
        is_active=False,
    )
    admin = User.objects.create_user(
        email="admin@suspended.io",
        password="Password123!",
        role=UserRole.ORG_ADMIN,
        organization=org,
    )
    client = APIClient()
    client.force_authenticate(user=admin)
    resp = client.get(reverse("branch-list"))
    assert resp.status_code == 403


@pytest.mark.django_db
def test_cross_tenant_mutation_and_super_admin_override():
    org_a = Organization.objects.create(name="Tenant Alpha", contact_email="a@alpha.io")
    org_b = Organization.objects.create(name="Tenant Beta", contact_email="b@beta.io")
    branch_b = Branch.objects.create(organization=org_b, name="Beta Berlin", code="BER")

    admin_a = User.objects.create_user(
        email="admin@alpha.io",
        password="Password123!",
        role=UserRole.ORG_ADMIN,
        organization=org_a,
    )
    super_admin = User.objects.create_superuser(
        email="root@skillsync.ai",
        password="Password123!",
        first_name="Root",
        last_name="Admin",
    )

    client = APIClient()
    client.force_authenticate(user=admin_a)
    assert (
        client.patch(
            reverse("branch-detail", args=[branch_b.id]),
            {"name": "Hijacked"},
            format="json",
        ).status_code
        == 404
    )
    assert client.delete(reverse("branch-detail", args=[branch_b.id])).status_code == 404
    assert (
        client.get(reverse("branch-list"), HTTP_X_ORGANIZATION_ID=str(org_b.id)).status_code == 403
    )

    # Super Admin may explicitly scope to an active tenant using X-Organization-ID
    client.force_authenticate(user=super_admin)
    scoped_resp = client.get(reverse("branch-list"), HTTP_X_ORGANIZATION_ID=str(org_b.id))
    assert scoped_resp.status_code == 200
    assert [b["code"] for b in scoped_resp.json()["results"]] == ["BER"]


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("role", "expected_overview_status"),
    [
        (UserRole.SUPER_ADMIN, 400),  # super_admin without assigned org
        (UserRole.ORG_ADMIN, 200),
        (UserRole.HR_MANAGER, 403),
        (UserRole.PROJECT_MANAGER, 403),
        (UserRole.TRAINING_COORDINATOR, 403),
        (UserRole.EMPLOYEE, 403),
    ],
)
def test_six_role_access_matrix_on_org_overview(role, expected_overview_status):
    org = Organization.objects.create(name="Matrix Corp", contact_email="m@matrix.io")
    target_org = None if role == UserRole.SUPER_ADMIN else org
    user = User.objects.create_user(
        email=f"{role}@matrix.io",
        password="Password123!",
        role=role,
        organization=target_org,
    )
    client = APIClient()
    client.force_authenticate(user=user)
    assert client.get(reverse("org-overview")).status_code == expected_overview_status
