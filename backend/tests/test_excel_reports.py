"""Tests for multi-sheet OpenPyXL Excel workforce report exports."""

import io

import pytest
from apps.accounts.models import User, UserRole
from apps.employees.models import Department, Employee
from apps.organizations.models import Organization
from openpyxl import load_workbook
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_excel_workforce_report_export_contains_expected_sheets():
    org = Organization.objects.create(name="XlsxOrg", slug="xlsxorg")
    hr = User.objects.create_user(
        email="hr@xlsx.org",
        password="Password123!",
        first_name="HR",
        last_name="Excel",
        role=UserRole.HR_MANAGER,
        organization=org,
    )
    dept = Department.objects.create(organization=org, name="Security", code="SEC")
    Employee.objects.create(
        organization=org,
        department=dept,
        first_name="Elena",
        last_name="Sec",
        email="elena@xlsx.org",
        employee_code="EMP-XL1",
        availability_percentage=65,
    )

    client = APIClient()
    client.force_authenticate(user=hr)
    resp = client.get("/api/v1/analytics/reports/excel/")
    assert resp.status_code == 200
    assert (
        resp["Content-Type"]
        == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    wb = load_workbook(io.BytesIO(resp.content))
    assert wb.sheetnames == [
        "Executive Overview",
        "Department Comparison",
        "Employees & Utilization",
    ]
    assert wb["Employees & Utilization"].cell(row=2, column=1).value == "EMP-XL1"
