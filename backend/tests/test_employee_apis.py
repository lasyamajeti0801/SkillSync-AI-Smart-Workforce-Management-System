"""Tests for employee CRUD APIs, filtering, self-profile, and employment history."""

import pytest
from apps.accounts.models import UserRole
from apps.employees.models import Department, Employee
from apps.organizations.models import Organization
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_employee_crud_search_and_rbac():
    org = Organization.objects.create(name="Talents Co", contact_email="hr@talents.io")
    dept = Department.objects.create(organization=org, name="Data Science", code="DS")
    hr = User.objects.create_user(
        email="hr@talents.io", password="Password123!", role=UserRole.HR_MANAGER, organization=org
    )
    emp_user = User.objects.create_user(
        email="dev@talents.io", password="Password123!", role=UserRole.EMPLOYEE, organization=org
    )

    client = APIClient()
    client.force_authenticate(user=emp_user)
    deny = client.post(
        reverse("employee-list"),
        {"first_name": "Test", "last_name": "User", "email": "x@talents.io", "job_title": "QA"},
        format="json",
    )
    assert deny.status_code == 403

    client.force_authenticate(user=hr)
    create_resp = client.post(
        reverse("employee-list"),
        {
            "first_name": "Priya",
            "last_name": "Nair",
            "email": "dev@talents.io",
            "job_title": "Senior Data Engineer",
            "department": str(dept.id),
            "years_of_experience": "6.0",
            "profile": {"highest_qualification": "B.Tech CS"},
        },
        format="json",
    )
    assert create_resp.status_code == 201
    emp_id = create_resp.json()["id"]
    assert create_resp.json()["employee_code"] == "EMP-0001"
    assert create_resp.json()["profile"]["highest_qualification"] == "B.Tech CS"

    search_resp = client.get(reverse("employee-list"), {"search": "Priya"})
    assert search_resp.status_code == 200
    assert search_resp.json()["count"] == 1

    hist_resp = client.post(
        reverse("employee-history", args=[emp_id]),
        {
            "company_name": "DataWave",
            "role_title": "Data Analyst",
            "start_date": "2020-01-15",
            "end_date": "2023-05-30",
        },
        format="json",
    )
    assert hist_resp.status_code == 201

    client.force_authenticate(user=emp_user)
    me_resp = client.patch(
        reverse("employee-me"),
        {"career_goal": "Principal Data Architect"},
        format="json",
    )
    assert me_resp.status_code == 200
    assert me_resp.json()["profile"]["career_goal"] == "Principal Data Architect"
    assert Employee.objects.get(id=emp_id).profile.career_goal == "Principal Data Architect"
