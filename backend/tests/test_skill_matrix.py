"""Tests for interactive employee x skill matrix endpoint and department filtering."""

import pytest
from apps.accounts.models import UserRole
from apps.employees.models import Department, Employee
from apps.organizations.models import Organization
from apps.skills.models import EmployeeSkill, Skill
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_skill_matrix_endpoint_and_department_filter():
    org = Organization.objects.create(name="Matrix Org", contact_email="hr@matrix.io")
    hr = User.objects.create_user(
        email="hr@matrix.io", password="Password123!", role=UserRole.HR_MANAGER, organization=org
    )
    dept_ai = Department.objects.create(organization=org, name="AI", code="AI")
    dept_ops = Department.objects.create(organization=org, name="Ops", code="OPS")
    emp_ai = Employee.objects.create(
        organization=org,
        first_name="Ava",
        last_name="Lin",
        email="ava@matrix.io",
        job_title="ML",
        department=dept_ai,
    )
    Employee.objects.create(
        organization=org,
        first_name="Ben",
        last_name="Roy",
        email="ben@matrix.io",
        job_title="SRE",
        department=dept_ops,
    )
    skill = Skill.objects.create(organization=org, name="PyTorch")
    EmployeeSkill.objects.create(
        organization=org, employee=emp_ai, skill=skill, proficiency_level=5
    )

    client = APIClient()
    client.force_authenticate(user=hr)
    resp = client.get(reverse("skill-matrix"), {"department": str(dept_ai.id)})
    assert resp.status_code == 200
    payload = resp.json()
    assert len(payload["skills"]) == 1
    assert len(payload["rows"]) == 1
    assert payload["rows"][0]["levels"][str(skill.id)] == 5
