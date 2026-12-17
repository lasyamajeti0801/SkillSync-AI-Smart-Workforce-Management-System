"""Tests for nested department and reporting manager organizational hierarchy."""

import pytest
from apps.accounts.models import UserRole
from apps.employees.models import Department, Employee, Team
from apps.organizations.models import Organization
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_org_chart_builds_department_and_reporting_trees():
    org = Organization.objects.create(name="Hierarchy Corp", contact_email="hr@hier.io")
    user = User.objects.create_user(
        email="hr@hier.io", password="Password123!", role=UserRole.HR_MANAGER, organization=org
    )
    root_dept = Department.objects.create(organization=org, name="Technology", code="TECH")
    sub_dept = Department.objects.create(
        organization=org, name="Applied ML", code="ML", parent=root_dept
    )
    Team.objects.create(organization=org, department=sub_dept, name="NLP Core")

    vp = Employee.objects.create(
        organization=org,
        first_name="Vikram",
        last_name="Seth",
        email="vp@hier.io",
        job_title="VP Engineering",
        department=root_dept,
    )
    ic = Employee.objects.create(
        organization=org,
        first_name="Clara",
        last_name="Wu",
        email="clara@hier.io",
        job_title="ML Engineer",
        department=sub_dept,
        manager=vp,
    )

    client = APIClient()
    client.force_authenticate(user=user)
    resp = client.get(reverse("employee-org-chart"))
    assert resp.status_code == 200
    data = resp.json()
    assert data["department_tree"][0]["code"] == "TECH"
    assert data["department_tree"][0]["sub_departments"][0]["code"] == "ML"
    assert data["reporting_tree"][0]["id"] == str(vp.id)
    assert data["reporting_tree"][0]["direct_reports"][0]["id"] == str(ic.id)
