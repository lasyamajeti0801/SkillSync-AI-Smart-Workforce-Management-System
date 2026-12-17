"""Tests for project skill requirement configuration and CSV bulk import."""

import pytest
from apps.accounts.models import UserRole
from apps.organizations.models import Organization
from apps.projects.models import Project
from apps.skills.models import Skill
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_project_skill_requirements_upsert_and_csv_import():
    org = Organization.objects.create(name="Req Org", contact_email="pm@req.io")
    pm = User.objects.create_user(
        email="pm@req.io", password="Password123!", role=UserRole.PROJECT_MANAGER, organization=org
    )
    proj = Project.objects.create(organization=org, name="Data Lake", code="DL-01")
    py = Skill.objects.create(organization=org, name="Python")

    client = APIClient()
    client.force_authenticate(user=pm)

    req_resp = client.post(
        reverse("project-requirements", args=[proj.id]),
        {"skill": str(py.id), "minimum_proficiency": 4, "required_headcount": 2},
        format="json",
    )
    assert req_resp.status_code == 201
    assert req_resp.json()["minimum_proficiency"] == 4

    csv_data = b"skill_name,minimum_proficiency,required_headcount,is_mandatory\nDocker,3,1,true\n"
    csv_file = SimpleUploadedFile("reqs.csv", csv_data, content_type="text/csv")
    imp_resp = client.post(
        reverse("project-import-requirements", args=[proj.id]),
        {"file": csv_file},
        format="multipart",
    )
    assert imp_resp.status_code == 200
    assert imp_resp.json()["imported_count"] == 1
    assert proj.skill_requirements.count() == 2
