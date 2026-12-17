"""Tests for Team CRUD and member assignment/removal workflows."""

import pytest
from apps.accounts.models import UserRole
from apps.employees.models import Department, Employee
from apps.organizations.models import Organization
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_team_crud_and_member_assignment():
    org = Organization.objects.create(name="Teams Org", contact_email="ops@teams.io")
    pm = User.objects.create_user(
        email="pm@teams.io",
        password="Password123!",
        role=UserRole.PROJECT_MANAGER,
        organization=org,
    )
    dept = Department.objects.create(organization=org, name="Engineering", code="ENG")
    emp = Employee.objects.create(
        organization=org,
        first_name="Noah",
        last_name="Brooks",
        email="noah@teams.io",
        job_title="Full Stack Engineer",
    )

    client = APIClient()
    client.force_authenticate(user=pm)
    team_resp = client.post(
        reverse("team-list"),
        {"name": "Core Platform", "department": str(dept.id), "lead": str(emp.id)},
        format="json",
    )
    assert team_resp.status_code == 201
    team_id = team_resp.json()["id"]

    assign_resp = client.post(
        reverse("team-assign-member", args=[team_id]),
        {"employee_id": str(emp.id)},
        format="json",
    )
    assert assign_resp.status_code == 200
    assert assign_resp.json()["member_count"] == 1

    remove_resp = client.post(
        reverse("team-remove-member", args=[team_id]),
        {"employee_id": str(emp.id)},
        format="json",
    )
    assert remove_resp.status_code == 200
    assert remove_resp.json()["member_count"] == 0
