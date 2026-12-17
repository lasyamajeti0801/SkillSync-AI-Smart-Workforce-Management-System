"""Tests for Employee, Department, Team, EmployeeProfile, and EmploymentHistory models."""

from datetime import date

import pytest
from apps.employees.models import Department, Employee, EmployeeProfile, EmploymentHistory, Team
from apps.organizations.models import Organization
from django.db import IntegrityError


@pytest.mark.django_db
def test_employee_auto_code_generation_and_relations():
    org = Organization.objects.create(name="People First", contact_email="hr@people.io")
    dept = Department.objects.create(organization=org, name="Engineering", code="ENG")
    team = Team.objects.create(organization=org, department=dept, name="Platform AI")

    emp1 = Employee.objects.create(
        organization=org,
        first_name="Liam",
        last_name="Patel",
        email="Liam.Patel@people.io",
        job_title="ML Engineer",
        department=dept,
        team=team,
        years_of_experience=5.5,
    )
    emp2 = Employee.objects.create(
        organization=org,
        first_name="Sofia",
        last_name="Chen",
        email="sofia.chen@people.io",
        job_title="Backend Architect",
        department=dept,
        manager=emp1,
    )
    assert emp1.employee_code == "EMP-0001"
    assert emp2.employee_code == "EMP-0002"
    assert emp1.email == "liam.patel@people.io"

    profile = EmployeeProfile.objects.create(
        organization=org,
        employee=emp1,
        highest_qualification="M.Sc. Computer Science",
        career_goal="Principal AI Architect",
    )
    history = EmploymentHistory.objects.create(
        organization=org,
        employee=emp1,
        company_name="CloudData Labs",
        role_title="Data Scientist",
        start_date=date(2021, 1, 1),
        end_date=date(2024, 6, 30),
    )
    assert profile.employee == emp1
    assert history.employee == emp1

    with pytest.raises(IntegrityError):
        Employee.objects.create(
            organization=org,
            first_name="Duplicate",
            last_name="Email",
            email="liam.patel@people.io",
            job_title="Engineer",
        )
