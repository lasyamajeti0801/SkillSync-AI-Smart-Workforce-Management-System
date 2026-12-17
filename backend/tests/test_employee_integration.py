"""End-to-end integration and tenant-isolation tests for employee management."""

import pytest
from apps.accounts.models import UserRole
from apps.employees.models import Department, Employee, Team
from apps.organizations.models import Organization
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_employee_department_team_cross_tenant_isolation():
    org_a = Organization.objects.create(name="Org Alpha", contact_email="hr@alpha.io")
    org_b = Organization.objects.create(name="Org Beta", contact_email="hr@beta.io")

    hr_a = User.objects.create_user(
        email="hr@alpha.io", password="Password123!", role=UserRole.HR_MANAGER, organization=org_a
    )
    dept_b = Department.objects.create(organization=org_b, name="Secret Dept", code="SEC")
    team_b = Team.objects.create(organization=org_b, department=dept_b, name="Secret Team")
    emp_b = Employee.objects.create(
        organization=org_b,
        first_name="Beta",
        last_name="Member",
        email="beta@beta.io",
        job_title="Analyst",
    )

    team_a = Team.objects.create(
        organization=org_a,
        department=Department.objects.create(organization=org_a, name="Alpha Eng", code="ENG"),
        name="Alpha Core",
    )

    client = APIClient()
    client.force_authenticate(user=hr_a)

    assert client.get(reverse("employee-detail", args=[emp_b.id])).status_code == 404
    assert client.get(reverse("department-detail", args=[dept_b.id])).status_code == 404
    assert client.get(reverse("team-detail", args=[team_b.id])).status_code == 404
    assert (
        client.post(
            reverse("team-assign-member", args=[team_a.id]),
            {"employee_id": str(emp_b.id)},
            format="json",
        ).status_code
        == 404
    )


@pytest.mark.django_db
def test_synthetic_csv_import_and_invalid_extension_rejected():
    org = Organization.objects.create(name="CSV Org", contact_email="hr@csv.io")
    for code, name in [("AIE", "AI"), ("ENG", "Engineering"), ("DATA", "Data"), ("OPS", "Ops")]:
        Department.objects.create(organization=org, code=code, name=name)

    hr = User.objects.create_user(
        email="hr@csv.io", password="Password123!", role=UserRole.HR_MANAGER, organization=org
    )
    client = APIClient()
    client.force_authenticate(user=hr)

    csv_bytes = (settings.PROJECT_ROOT / "datasets" / "synthetic_employees.csv").read_bytes()
    csv_file = SimpleUploadedFile("synthetic_employees.csv", csv_bytes, content_type="text/csv")
    resp = client.post(reverse("employee-import"), {"file": csv_file}, format="multipart")
    assert resp.status_code == 200
    assert resp.json()["created_count"] == 5

    bad_file = SimpleUploadedFile("bad.txt", b"hello", content_type="text/plain")
    bad_resp = client.post(reverse("employee-import"), {"file": bad_file}, format="multipart")
    assert bad_resp.status_code == 400
