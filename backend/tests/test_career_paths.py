"""Tests for career paths configuration and AI readiness roadmap recommendations."""

import pytest
from apps.accounts.models import User, UserRole
from apps.employees.models import Employee
from apps.organizations.models import Organization
from apps.skills.models import EmployeeSkill, Skill
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_career_path_recommendation_and_roadmap_persistence():
    org = Organization.objects.create(name="CarOrg", slug="carorg")
    hr = User.objects.create_user(
        email="hr@car.org",
        password="Password123!",
        first_name="HR",
        last_name="Lead",
        role=UserRole.HR_MANAGER,
        organization=org,
    )
    emp_user = User.objects.create_user(
        email="dev@car.org",
        password="Password123!",
        first_name="Sam",
        last_name="Dev",
        role=UserRole.EMPLOYEE,
        organization=org,
    )
    emp = Employee.objects.create(
        organization=org,
        user=emp_user,
        first_name="Sam",
        last_name="Dev",
        email="dev@car.org",
        employee_code="EMP-CR1",
        years_of_experience=4,
    )
    py = Skill.objects.create(organization=org, name="Python", normalized_name="python")
    EmployeeSkill.objects.create(organization=org, employee=emp, skill=py, proficiency_level=5)

    client = APIClient()
    client.force_authenticate(user=hr)
    p1 = client.post(
        "/api/v1/careers/paths/",
        {
            "role_title": "Principal Python Engineer",
            "seniority_level": "Principal",
            "required_skills": [
                {"skill_name": "Python", "minimum_proficiency": 4},
                {"skill_name": "Kubernetes", "minimum_proficiency": 3},
            ],
        },
        format="json",
    )
    assert p1.status_code == 201

    client.force_authenticate(user=emp_user)
    rec = client.post(
        "/api/v1/careers/roadmaps/recommend/",
        {"career_goal": "Grow to Principal Engineering"},
        format="json",
    )
    assert rec.status_code == 201
    assert rec.data["advisory_only"] is True
    assert "Kubernetes" in rec.data["recommendations"][0]["missing_skills"]
    assert rec.data["saved_roadmap"]["role_title"] == "Principal Python Engineer"
