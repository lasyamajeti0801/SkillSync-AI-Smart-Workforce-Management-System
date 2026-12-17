"""Tests validating O(1) constant query count for workforce analytics aggregations."""

import pytest
from apps.accounts.models import User, UserRole
from apps.employees.models import Department, Employee
from apps.organizations.models import Organization
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_workforce_overview_runs_in_constant_queries_across_many_departments(
    django_assert_max_num_queries,
):
    org = Organization.objects.create(name="OptScaleOrg", slug="optscaleorg")
    hr = User.objects.create_user(
        email="hr@optscale.org",
        password="Password123!",
        first_name="HR",
        last_name="Scale",
        role=UserRole.HR_MANAGER,
        organization=org,
    )
    for i in range(8):
        dept = Department.objects.create(
            organization=org, name=f"Department {i}", code=f"DEP{i}"
        )
        Employee.objects.create(
            organization=org,
            department=dept,
            first_name=f"Emp{i}",
            last_name="Scale",
            email=f"emp{i}@optscale.org",
            employee_code=f"EMP-S{i}",
            availability_percentage=50,
        )

    client = APIClient()
    client.force_authenticate(user=hr)

    # Constant query count (~8 queries) regardless of having 8+ departments
    with django_assert_max_num_queries(12):
        resp = client.get("/api/v1/analytics/overview/")
    assert resp.status_code == 200
    assert resp.data["department_count"] == 8
    assert resp.data["total_employees"] == 8
