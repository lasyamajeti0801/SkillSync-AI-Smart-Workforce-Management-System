"""Tests for Project, Milestone, and Task CRUD APIs and progress recalculation."""

import pytest
from apps.accounts.models import UserRole
from apps.organizations.models import Organization
from apps.projects.models import TaskStatus
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_project_milestone_task_crud_and_progress_recalc():
    org = Organization.objects.create(name="Proj API Org", contact_email="pm@projapi.io")
    pm = User.objects.create_user(
        email="pm@projapi.io",
        password="Password123!",
        role=UserRole.PROJECT_MANAGER,
        organization=org,
    )
    client = APIClient()
    client.force_authenticate(user=pm)

    proj_resp = client.post(
        reverse("project-list"),
        {"name": "Analytics Portal", "code": "ANP-1", "status": "active", "priority": "high"},
        format="json",
    )
    assert proj_resp.status_code == 201
    proj_id = proj_resp.json()["id"]

    ms_resp = client.post(
        reverse("project-milestone-list"),
        {"project": proj_id, "title": "MVP Launch"},
        format="json",
    )
    assert ms_resp.status_code == 201

    t1 = client.post(
        reverse("project-task-list"),
        {"project": proj_id, "title": "API Endpoints", "status": TaskStatus.DONE},
        format="json",
    )
    t2 = client.post(
        reverse("project-task-list"),
        {"project": proj_id, "title": "UI Polish", "status": TaskStatus.TODO},
        format="json",
    )
    assert t1.status_code == 201 and t2.status_code == 201

    detail = client.get(reverse("project-detail", args=[proj_id]))
    assert detail.status_code == 200
    assert detail.json()["progress_percentage"] == 50
