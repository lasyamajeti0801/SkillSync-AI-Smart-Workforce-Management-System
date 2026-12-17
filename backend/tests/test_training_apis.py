"""API tests for training course management, RBAC, stats, and calendar."""

from datetime import timedelta

import pytest
from apps.accounts.models import User, UserRole
from apps.organizations.models import Organization
from apps.skills.models import Skill
from django.utils import timezone
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_training_course_crud_stats_and_calendar():
    org = Organization.objects.create(name="TrainOrg", slug="trainorg")
    coord = User.objects.create_user(
        email="coord@train.org",
        password="Password123!",
        first_name="Tina",
        last_name="Coord",
        role=UserRole.TRAINING_COORDINATOR,
        organization=org,
    )
    emp = User.objects.create_user(
        email="emp@train.org",
        password="Password123!",
        first_name="Sam",
        last_name="Staff",
        role=UserRole.EMPLOYEE,
        organization=org,
    )
    skill = Skill.objects.create(organization=org, name="React", normalized_name="react")

    client = APIClient()

    # Employee cannot create courses (403)
    client.force_authenticate(user=emp)
    assert (
        client.post(
            "/api/v1/training/courses/",
            {"title": "Unauthorized", "code": "CRS-NO"},
            format="json",
        ).status_code
        == 403
    )

    # Coordinator creates course with upcoming session & skill mapping
    client.force_authenticate(user=coord)
    session_dt = (timezone.now() + timedelta(days=5)).isoformat()
    create_resp = client.post(
        "/api/v1/training/courses/",
        {
            "title": "Modern React & TypeScript",
            "code": "CRS-FE-201",
            "category": "Frontend",
            "level": "intermediate",
            "duration_hours": "8.0",
            "session_date": session_dt,
            "target_skills": [str(skill.id)],
        },
        format="json",
    )
    assert create_resp.status_code == 201
    assert create_resp.data["target_skill_names"] == ["React"]

    stats_resp = client.get("/api/v1/training/courses/stats/")
    assert stats_resp.status_code == 200
    assert stats_resp.data["total_courses"] == 1
    assert len(stats_resp.data["upcoming_sessions"]) == 1

    cal_resp = client.get("/api/v1/training/calendar/")
    assert cal_resp.status_code == 200
    assert len(cal_resp.data["sessions"]) == 1
