"""Tests for internal job postings and RBAC controls."""

import pytest
from apps.accounts.models import User, UserRole
from apps.organizations.models import Organization
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_internal_job_postings_crud_and_rbac():
    org = Organization.objects.create(name="JobOrg", slug="joborg")
    hr = User.objects.create_user(
        email="hr@job.org",
        password="Password123!",
        first_name="HR",
        last_name="Recruiter",
        role=UserRole.HR_MANAGER,
        organization=org,
    )
    emp = User.objects.create_user(
        email="emp@job.org",
        password="Password123!",
        first_name="Dev",
        last_name="Look",
        role=UserRole.EMPLOYEE,
        organization=org,
    )

    client = APIClient()
    client.force_authenticate(user=emp)
    assert (
        client.post(
            "/api/v1/careers/jobs/",
            {"title": "Unauthorized", "code": "JOB-NO"},
            format="json",
        ).status_code
        == 403
    )

    client.force_authenticate(user=hr)
    created = client.post(
        "/api/v1/careers/jobs/",
        {
            "title": "Senior Staff Engineer",
            "code": "JOB-001",
            "department_name": "Engineering",
            "required_skills": ["Python", "PostgreSQL"],
        },
        format="json",
    )
    assert created.status_code == 201

    client.force_authenticate(user=emp)
    listing = client.get("/api/v1/careers/jobs/")
    assert listing.status_code == 200
    assert listing.data["results"][0]["code"] == "JOB-001"
