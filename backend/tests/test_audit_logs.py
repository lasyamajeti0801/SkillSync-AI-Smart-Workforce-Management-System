"""Tests for immutable audit logging across mutations, security denials, and RBAC."""

import pytest
from apps.accounts.models import User, UserRole
from apps.audit.models import AuditEventType, AuditLog
from apps.organizations.models import Organization
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_audit_middleware_logs_mutations_security_denials_and_tenant_scope():
    org = Organization.objects.create(name="AudOrg", slug="audorg")
    admin = User.objects.create_user(
        email="admin@aud.org",
        password="Password123!",
        first_name="Ada",
        last_name="Admin",
        role=UserRole.ORG_ADMIN,
        organization=org,
    )
    emp = User.objects.create_user(
        email="emp@aud.org",
        password="Password123!",
        first_name="Sam",
        last_name="Staff",
        role=UserRole.EMPLOYEE,
        organization=org,
    )

    client = APIClient()

    # Unauthorized employee access to audit logs returns 403 and records SECURITY_EVENT
    client.force_authenticate(user=emp)
    deny = client.get("/api/v1/audit/logs/")
    assert deny.status_code == 403
    assert AuditLog.objects.filter(
        event_type=AuditEventType.SECURITY_EVENT, status_code=403
    ).exists()

    # Admin creates a department -> DATA_MUTATION logged cleanly
    client.force_authenticate(user=admin)
    create_dept = client.post(
        "/api/v1/employees/departments/",
        {"name": "Security Ops", "code": "SECOPS"},
        format="json",
    )
    assert create_dept.status_code == 201
    assert AuditLog.objects.filter(
        organization=org,
        actor=admin,
        event_type=AuditEventType.DATA_MUTATION,
        status_code=201,
    ).exists()

    logs_resp = client.get("/api/v1/audit/logs/")
    assert logs_resp.status_code == 200
    assert len(logs_resp.data["results"]) >= 1
