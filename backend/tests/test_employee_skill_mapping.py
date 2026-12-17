"""Tests for EmployeeSkill mapping, self-edit RBAC, and bulk assignment."""

import pytest
from apps.accounts.models import UserRole
from apps.employees.models import Employee
from apps.organizations.models import Organization
from apps.skills.models import Skill
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_employee_skill_mapping_bulk_assign_and_self_rbac():
    org = Organization.objects.create(name="Mapping Org", contact_email="hr@map.io")
    hr = User.objects.create_user(
        email="hr@map.io", password="Password123!", role=UserRole.HR_MANAGER, organization=org
    )
    emp_user = User.objects.create_user(
        email="dev@map.io", password="Password123!", role=UserRole.EMPLOYEE, organization=org
    )
    emp1 = Employee.objects.create(
        organization=org,
        user=emp_user,
        first_name="Dev",
        last_name="One",
        email="dev@map.io",
        job_title="SWE",
    )
    emp2 = Employee.objects.create(
        organization=org, first_name="Other", last_name="Two", email="other@map.io", job_title="QA"
    )
    py_skill = Skill.objects.create(organization=org, name="Python")
    sql_skill = Skill.objects.create(organization=org, name="PostgreSQL")

    client = APIClient()
    client.force_authenticate(user=hr)
    bulk_resp = client.post(
        reverse("employee-skill-bulk-assign"),
        {
            "employee": str(emp1.id),
            "skills": [
                {"skill": str(py_skill.id), "proficiency_level": 4, "years_used": 4.0},
                {"skill": str(sql_skill.id), "proficiency_level": 3, "years_used": 2.5},
            ],
        },
        format="json",
    )
    assert bulk_resp.status_code == 200
    assert len(bulk_resp.json()) == 2

    # Employee cannot assign skills to another employee
    client.force_authenticate(user=emp_user)
    forbidden = client.post(
        reverse("employee-skill-list"),
        {"employee": str(emp2.id), "skill": str(py_skill.id), "proficiency_level": 2},
        format="json",
    )
    assert forbidden.status_code == 403
