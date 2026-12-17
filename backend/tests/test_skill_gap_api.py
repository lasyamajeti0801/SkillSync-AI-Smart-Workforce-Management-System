"""Tests for employee and department skill gap REST endpoints."""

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
def test_employee_and_department_skill_gap_endpoints():
    org = Organization.objects.create(name="Gap Org", contact_email="hr@gap.io")
    hr = User.objects.create_user(
        email="hr@gap.io", password="Password123!", role=UserRole.HR_MANAGER, organization=org
    )
    dept = Department.objects.create(organization=org, name="Cloud", code="CLD")
    emp = Employee.objects.create(
        organization=org,
        first_name="Sam",
        last_name="Lee",
        email="sam@gap.io",
        job_title="SRE",
        department=dept,
    )
    py = Skill.objects.create(organization=org, name="Python")
    k8s = Skill.objects.create(organization=org, name="Kubernetes")
    EmployeeSkill.objects.create(organization=org, employee=emp, skill=py, proficiency_level=4)

    client = APIClient()
    client.force_authenticate(user=hr)

    gap_resp = client.post(
        reverse("skill-gap-analysis"),
        {"employee_id": str(emp.id), "required_skills": {"Python": 4, "Kubernetes": 4}},
        format="json",
    )
    assert gap_resp.status_code == 200
    assert gap_resp.json()["gap_score"] == 0.5
    assert gap_resp.json()["missing_skills"][0]["skill"] == k8s.name

    dept_resp = client.get(reverse("skill-gap-department-report"))
    assert dept_resp.status_code == 200
    assert dept_resp.json()["departments"][0]["department_code"] == "CLD"
    assert dept_resp.json()["departments"][0]["employee_count"] == 1
