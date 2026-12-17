"""Tests for Excel (.xlsx) and CSV employee bulk import, duplicate handling, and template download."""

import io

import pytest
from apps.accounts.models import UserRole
from apps.employees.models import Department, Employee
from apps.organizations.models import Organization
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from openpyxl import Workbook
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_excel_import_template_and_bulk_import_validation():
    org = Organization.objects.create(name="Bulk Org", contact_email="hr@bulk.io")
    Department.objects.create(organization=org, name="Engineering", code="ENG")
    hr = User.objects.create_user(
        email="hr@bulk.io", password="Password123!", role=UserRole.HR_MANAGER, organization=org
    )
    client = APIClient()
    client.force_authenticate(user=hr)

    tpl_resp = client.get(reverse("employee-import-template"))
    assert tpl_resp.status_code == 200
    assert "spreadsheetml" in tpl_resp["Content-Type"]

    wb = Workbook()
    ws = wb.active
    ws.append(
        ["first_name", "last_name", "email", "job_title", "department_code", "years_of_experience"]
    )
    ws.append(["Alex", "Rivera", "alex@bulk.io", "Backend Developer", "ENG", 4.5])
    ws.append(["Dup", "Rivera", "alex@bulk.io", "Backend Developer", "ENG", 2.0])
    ws.append(["MissingEmail", "Row", "", "Analyst", "ENG", 1.0])
    buf = io.BytesIO()
    wb.save(buf)

    upload = SimpleUploadedFile(
        "employees.xlsx",
        buf.getvalue(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    resp = client.post(reverse("employee-import"), {"file": upload}, format="multipart")
    assert resp.status_code == 200
    data = resp.json()
    assert data["created_count"] == 1
    assert data["skipped_count"] == 2
    assert len(data["errors"]) == 2
    assert Employee.objects.filter(organization=org, email="alex@bulk.io").exists()
