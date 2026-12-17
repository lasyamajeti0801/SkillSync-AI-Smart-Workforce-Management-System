"""API tests for XGBoost workforce demand forecasting and persistence."""

import pytest
from apps.accounts.models import User, UserRole
from apps.analytics.models import WorkforceForecast
from apps.employees.models import Department, Employee
from apps.organizations.models import Organization
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_workforce_forecast_endpoint_generates_and_persists_forecasts():
    org = Organization.objects.create(name="ForeOrg", slug="foreorg")
    hr = User.objects.create_user(
        email="hr@fore.org",
        password="Password123!",
        first_name="HR",
        last_name="Planner",
        role=UserRole.HR_MANAGER,
        organization=org,
    )
    dept = Department.objects.create(organization=org, name="Engineering", code="ENG")
    Employee.objects.create(
        organization=org,
        department=dept,
        first_name="Maya",
        last_name="Eng",
        email="maya@fore.org",
        employee_code="EMP-F77",
    )

    client = APIClient()
    client.force_authenticate(user=hr)
    resp = client.post("/api/v1/analytics/forecasts/", {"horizon_months": 3}, format="json")
    assert resp.status_code == 200
    assert resp.data["model"] == "XGBRegressor"
    assert resp.data["evaluation"]["is_synthetic_baseline"] is True
    assert WorkforceForecast.objects.filter(organization=org).count() >= 1
