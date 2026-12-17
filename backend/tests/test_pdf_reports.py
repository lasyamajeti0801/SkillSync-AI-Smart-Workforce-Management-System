"""Tests for downloadable ReportLab PDF workforce analytics reports."""

import pytest
from apps.accounts.models import User, UserRole
from apps.employees.models import Department, Employee
from apps.organizations.models import Organization
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_pdf_workforce_report_download_and_rbac():
    org = Organization.objects.create(name="PdfOrg", slug="pdforg")
    hr = User.objects.create_user(
        email="hr@pdf.org",
        password="Password123!",
        first_name="HR",
        last_name="Reports",
        role=UserRole.HR_MANAGER,
        organization=org,
    )
    emp = User.objects.create_user(
        email="emp@pdf.org",
        password="Password123!",
        first_name="Emp",
        last_name="User",
        role=UserRole.EMPLOYEE,
        organization=org,
    )
    dept = Department.objects.create(organization=org, name="Data Science", code="DS")
    Employee.objects.create(
        organization=org,
        department=dept,
        first_name="Ada",
        last_name="ML",
        email="ada@pdf.org",
        employee_code="EMP-PDF1",
    )

    client = APIClient()
    client.force_authenticate(user=emp)
    assert client.get("/api/v1/analytics/reports/pdf/").status_code == 403

    client.force_authenticate(user=hr)
    resp = client.get("/api/v1/analytics/reports/pdf/")
    assert resp.status_code == 200
    assert resp["Content-Type"] == "application/pdf"
    assert resp.content.startswith(b"%PDF")
