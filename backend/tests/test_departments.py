"""Tests for department CRUD, manager assignment, and department analytics."""

import pytest
from apps.accounts.models import UserRole
from apps.employees.models import Department, Employee
from apps.organizations.models import Organization
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_department_crud_and_analytics():
    org = Organization.objects.create(name="Dept Org", contact_email="hr@dept.io")
    hr = User.objects.create_user(
        email="hr@dept.io", password="Password123!", role=UserRole.HR_MANAGER, organization=org
    )
    lead = Employee.objects.create(
        organization=org,
        first_name="Elena",
        last_name="Vance",
        email="elena@dept.io",
        job_title="Engineering Director",
        years_of_experience=9.0,
        availability_percentage=75,
    )

    client = APIClient()
    client.force_authenticate(user=hr)
    create_resp = client.post(
        reverse("department-list"),
        {"name": "AI Engineering", "code": "AIE", "manager": str(lead.id)},
        format="json",
    )
    assert create_resp.status_code == 201
    dept_id = create_resp.json()["id"]
    assert create_resp.json()["manager_name"] == "Elena Vance"

    lead.department = Department.objects.get(id=dept_id)
    lead.save()

    analytics_resp = client.get(reverse("department-analytics"))
    assert analytics_resp.status_code == 200
    row = analytics_resp.json()["departments"][0]
    assert row["code"] == "AIE"
    assert row["headcount"] == 1
    assert row["avg_experience"] == 9.0
    assert row["avg_availability"] == 75.0
