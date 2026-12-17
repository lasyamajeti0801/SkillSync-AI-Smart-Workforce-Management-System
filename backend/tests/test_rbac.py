"""Tests for 6-role RBAC capability matrix and endpoint access controls."""

import pytest
from apps.accounts.models import Permission, RolePermission, UserRole
from apps.accounts.permissions import user_has_capability
from apps.organizations.models import Organization
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_rbac_matrix_and_custom_db_permission_grant():
    org = Organization.objects.create(name="RBAC Corp", contact_email="rbac@corp.io")
    employee = User.objects.create_user(
        email="emp@corp.io", password="Password123!", role=UserRole.EMPLOYEE, organization=org
    )
    org_admin = User.objects.create_user(
        email="admin@corp.io", password="Password123!", role=UserRole.ORG_ADMIN, organization=org
    )

    client = APIClient()
    client.force_authenticate(user=employee)
    assert client.get(reverse("auth-permissions-matrix")).status_code == 403
    assert client.get(reverse("org-settings")).status_code == 403
    assert client.post(reverse("branch-list"), {"name": "NY", "code": "NY"}).status_code == 403
    assert client.get(reverse("branch-list")).status_code == 200

    my_perms = client.get(reverse("auth-my-permissions"))
    assert my_perms.status_code == 200
    assert "assessments.take" in my_perms.json()["capabilities"]

    client.force_authenticate(user=org_admin)
    assert client.get(reverse("auth-permissions-matrix")).status_code == 200
    assert client.get(reverse("org-settings")).status_code == 200

    custom_perm = Permission.objects.create(
        code="reports.beta_export", module="analytics", description="Beta export"
    )
    RolePermission.objects.create(role=UserRole.HR_MANAGER, permission=custom_perm)
    hr_user = User.objects.create_user(
        email="hr@corp.io", password="Password123!", role=UserRole.HR_MANAGER, organization=org
    )
    assert user_has_capability(hr_user, "reports.beta_export") is True
    assert user_has_capability(employee, "reports.beta_export") is False
