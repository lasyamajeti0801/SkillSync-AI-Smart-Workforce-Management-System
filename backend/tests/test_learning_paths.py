"""Tests for personalized sequential learning path generation."""

import pytest
from apps.accounts.models import User, UserRole
from apps.employees.models import Employee
from apps.organizations.models import Organization
from apps.skills.models import EmployeeSkill, Skill
from apps.training.models import CourseLevel, TrainingCourse
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_generate_personalized_learning_path_orders_progressive_courses():
    org = Organization.objects.create(name="PathOrg", slug="pathorg")
    user = User.objects.create_user(
        email="emp@path.org",
        password="Password123!",
        first_name="Owen",
        last_name="Gray",
        role=UserRole.EMPLOYEE,
        organization=org,
    )
    emp = Employee.objects.create(
        organization=org,
        user=user,
        first_name="Owen",
        last_name="Gray",
        email="emp@path.org",
        employee_code="EMP-701",
    )
    py = Skill.objects.create(organization=org, name="Python", normalized_name="python")
    EmployeeSkill.objects.create(organization=org, employee=emp, skill=py, proficiency_level=2)

    c_adv = TrainingCourse.objects.create(
        organization=org,
        title="Advanced Python Async",
        code="CRS-ADV",
        level=CourseLevel.ADVANCED,
    )
    c_beg = TrainingCourse.objects.create(
        organization=org,
        title="Python Foundations",
        code="CRS-BEG",
        level=CourseLevel.BEGINNER,
    )
    c_adv.target_skills.add(py)
    c_beg.target_skills.add(py)

    client = APIClient()
    client.force_authenticate(user=user)
    resp = client.post(
        "/api/v1/training/learning-paths/generate/",
        {"target_role": "Backend Architect"},
        format="json",
    )
    assert resp.status_code == 201
    assert resp.data["target_role"] == "Backend Architect"
    ordered = resp.data["ordered_courses"]
    assert len(ordered) == 2
    assert ordered[0]["code"] == "CRS-BEG"
    assert ordered[1]["code"] == "CRS-ADV"
