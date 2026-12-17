"""Tests for human manager allocation proposal, approval, and over-allocation guards."""

import pytest
from apps.accounts.models import User, UserRole
from apps.employees.models import Employee
from apps.organizations.models import Organization
from apps.projects.models import AssignmentStatus, Project
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_allocation_approval_syncs_availability_and_blocks_overallocation():
    org = Organization.objects.create(name="ApproveOrg", slug="approveorg")
    pm = User.objects.create_user(
        email="pm@approve.org",
        password="Password123!",
        first_name="Project",
        last_name="Lead",
        role=UserRole.PROJECT_MANAGER,
        organization=org,
    )
    emp = Employee.objects.create(
        organization=org,
        first_name="Alex",
        last_name="Dev",
        email="alex@approve.org",
        employee_code="EMP-301",
        availability_percentage=100,
    )
    p1 = Project.objects.create(organization=org, name="Alpha", code="PRJ-A", project_manager=pm)
    p2 = Project.objects.create(organization=org, name="Beta", code="PRJ-B", project_manager=pm)

    client = APIClient()
    client.force_authenticate(user=pm)

    # Propose 60% on Alpha
    prop1 = client.post(
        f"/api/v1/projects/{p1.id}/propose-allocation/",
        {"employee": str(emp.id), "allocation_percentage": 60, "role_on_project": "Lead Dev"},
        format="json",
    )
    assert prop1.status_code == 201
    assert prop1.data["status"] == AssignmentStatus.PROPOSED
    a1_id = prop1.data["id"]

    # Approve Alpha -> availability drops to 40%
    dec1 = client.post(
        f"/api/v1/projects/allocations/{a1_id}/decide/",
        {"decision": "approve"},
        format="json",
    )
    assert dec1.status_code == 200
    assert dec1.data["status"] == AssignmentStatus.APPROVED
    assert dec1.data["employee_availability_percentage"] == 40
    emp.refresh_from_db()
    assert emp.availability_percentage == 40

    # Propose 50% on Beta -> flagged would_overallocate; approval blocked without override
    prop2 = client.post(
        f"/api/v1/projects/{p2.id}/propose-allocation/",
        {"employee": str(emp.id), "allocation_percentage": 50},
        format="json",
    )
    assert prop2.status_code == 201
    assert prop2.data["would_overallocate"] is True
    a2_id = prop2.data["id"]

    dec2_blocked = client.post(
        f"/api/v1/projects/allocations/{a2_id}/decide/",
        {"decision": "approve"},
        format="json",
    )
    assert dec2_blocked.status_code == 400

    # Rejecting Beta keeps availability at 40%
    dec2_reject = client.post(
        f"/api/v1/projects/allocations/{a2_id}/decide/",
        {"decision": "reject"},
        format="json",
    )
    assert dec2_reject.status_code == 200
    assert dec2_reject.data["status"] == AssignmentStatus.REJECTED
    assert dec2_reject.data["employee_availability_percentage"] == 40
