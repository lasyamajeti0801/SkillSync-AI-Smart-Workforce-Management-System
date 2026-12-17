"""API tests for workforce analytics overview, utilization, and department comparison."""

import pytest
from apps.accounts.models import User, UserRole
from apps.employees.models import Department, Employee
from apps.organizations.models import Organization
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_workforce_analytics_overview_aggregates_real_tenant_metrics():
    org = Organization.objects.create(name="OvOrg", slug="ovorg")
    hr = User.objects.create_user(
        email="hr@ov.org",
        password="Password123!",
        first_name="HR",
        last_name="Lead",
        role=UserRole.HR_MANAGER,
        organization=org,
    )
    dept = Department.objects.create(organization=org, name="Platform", code="PLT")
    Employee.objects.create(
        organization=org,
        department=dept,
        first_name="Sam",
        last_name="SRE",
        email="sam@ov.org",
        employee_code="EMP-O1",
        availability_percentage=40,
    )

    client = APIClient()
    client.force_authenticate(user=hr)
    resp = client.get("/api/v1/analytics/overview/")
    assert resp.status_code == 200
    assert resp.data["total_employees"] == 1
    assert resp.data["average_utilization_pct"] == 60.0
    assert resp.data["department_comparison"][0]["department_name"] == "Platform"
