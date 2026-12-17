"""Tests for employee workload tracking, availability sync, and over-allocation detection."""

import pytest
from apps.accounts.models import UserRole
from apps.employees.availability import sync_employee_availability
from apps.employees.models import Employee
from apps.organizations.models import Organization
from apps.projects.models import AssignmentStatus, Project, ProjectAssignment
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_availability_tracking_and_overallocation_detection():
    org = Organization.objects.create(name="Avail Org", contact_email="pm@avail.io")
    pm = User.objects.create_user(
        email="pm@avail.io",
        password="Password123!",
        role=UserRole.PROJECT_MANAGER,
        organization=org,
    )
    emp = Employee.objects.create(
        organization=org,
        first_name="Mia",
        last_name="Cole",
        email="mia@avail.io",
        job_title="DevOps",
    )
    p1 = Project.objects.create(organization=org, name="Proj 1", code="P1")
    p2 = Project.objects.create(organization=org, name="Proj 2", code="P2")

    ProjectAssignment.objects.create(
        organization=org,
        project=p1,
        employee=emp,
        allocation_percentage=70,
        status=AssignmentStatus.APPROVED,
    )
    ProjectAssignment.objects.create(
        organization=org,
        project=p2,
        employee=emp,
        allocation_percentage=50,
        status=AssignmentStatus.APPROVED,
    )
    remaining = sync_employee_availability(emp)
    assert remaining == 0

    client = APIClient()
    client.force_authenticate(user=pm)
    resp = client.get(reverse("employee-availability"))
    assert resp.status_code == 200
    assert resp.json()["over_allocated_count"] == 1
    assert resp.json()["employees"][0]["allocated_percentage"] == 120
    assert resp.json()["employees"][0]["is_over_allocated"] is True
