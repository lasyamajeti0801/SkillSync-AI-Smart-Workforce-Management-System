"""Tests for system administration health telemetry, permissions catalog, and data retention."""

from datetime import timedelta

import pytest
from apps.accounts.models import User, UserRole
from apps.audit.models import AuditEventType, AuditLog
from apps.organizations.models import Organization, OrganizationSettings
from django.utils import timezone
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_system_health_permissions_and_retention_cleanup():
    org = Organization.objects.create(name="SysOrg", slug="sysorg")
    OrganizationSettings.objects.create(organization=org, data_retention_days=90)
    admin = User.objects.create_user(
        email="admin@sys.org",
        password="Password123!",
        first_name="Sys",
        last_name="Admin",
        role=UserRole.ORG_ADMIN,
        organization=org,
    )
    emp = User.objects.create_user(
        email="emp@sys.org",
        password="Password123!",
        first_name="Emp",
        last_name="User",
        role=UserRole.EMPLOYEE,
        organization=org,
    )

    old_log = AuditLog.objects.create(
        organization=org,
        actor=emp,
        actor_email=emp.email,
        event_type=AuditEventType.DATA_MUTATION,
        action="post:/api/v1/old",
    )
    AuditLog.objects.filter(id=old_log.id).update(
        created_at=timezone.now() - timedelta(days=120)
    )

    client = APIClient()
    client.force_authenticate(user=emp)
    assert client.get("/api/v1/organizations/system-health/").status_code == 403

    client.force_authenticate(user=admin)
    health = client.get("/api/v1/organizations/system-health/")
    assert health.status_code == 200
    assert health.data["status"] == "healthy"
    assert health.data["database"]["connected"] is True

    perms = client.get("/api/v1/organizations/permissions/")
    assert perms.status_code == 200
    assert "super_admin" in perms.data["role_capabilities"]

    prune = client.post("/api/v1/organizations/retention/apply/")
    assert prune.status_code == 200
    assert prune.data["retention_days"] == 90
    assert prune.data["pruned_records"] >= 1
