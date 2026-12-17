"""Tests for training progress tracking, skill updates upon completion, and feedback."""

import pytest
from apps.accounts.models import User, UserRole
from apps.employees.models import Employee
from apps.organizations.models import Organization
from apps.skills.models import EmployeeSkill, Skill
from apps.training.models import EnrollmentStatus, TrainingCourse
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_training_progress_completion_updates_skills_and_feedback_stats():
    org = Organization.objects.create(name="ProgOrg", slug="progorg")
    user = User.objects.create_user(
        email="learner@prog.org",
        password="Password123!",
        first_name="Zoe",
        last_name="Park",
        role=UserRole.EMPLOYEE,
        organization=org,
    )
    emp = Employee.objects.create(
        organization=org,
        user=user,
        first_name="Zoe",
        last_name="Park",
        email="learner@prog.org",
        employee_code="EMP-801",
    )
    docker = Skill.objects.create(organization=org, name="Docker", normalized_name="docker")
    course = TrainingCourse.objects.create(
        organization=org,
        title="Docker Containers Mastery",
        code="CRS-DOC",
        target_proficiency=4,
    )
    course.target_skills.add(docker)

    client = APIClient()
    client.force_authenticate(user=user)
    enroll = client.post(
        "/api/v1/training/enrollments/",
        {"course": str(course.id)},
        format="json",
    )
    assert enroll.status_code == 201
    eid = enroll.data["id"]

    mid = client.post(
        f"/api/v1/training/enrollments/{eid}/progress/",
        {"progress_percentage": 50},
        format="json",
    )
    assert mid.status_code == 200
    assert mid.data["status"] == EnrollmentStatus.IN_PROGRESS

    done = client.post(
        f"/api/v1/training/enrollments/{eid}/progress/",
        {"progress_percentage": 100},
        format="json",
    )
    assert done.status_code == 200
    assert done.data["status"] == EnrollmentStatus.COMPLETED
    assert done.data["completed_at"] is not None

    emp_skill = EmployeeSkill.objects.get(organization=org, employee=emp, skill=docker)
    assert emp_skill.proficiency_level == 4

    fb = client.post(
        f"/api/v1/training/enrollments/{eid}/feedback/",
        {"rating": 5, "effectiveness_score": 4, "comments": "Great labs"},
        format="json",
    )
    assert fb.status_code == 201
    assert fb.data["rating"] == 5

    stats = client.get("/api/v1/training/courses/stats/")
    assert stats.status_code == 200
    assert stats.data["completion_rate"] == 100.0
    assert stats.data["average_rating"] == 5.0
