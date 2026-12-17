"""API tests for SHAP TreeExplainer model explainability endpoints."""

import pytest
from apps.accounts.models import User, UserRole
from apps.employees.models import Employee
from apps.organizations.models import Organization
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_shap_explainability_endpoint_supports_training_and_forecast():
    org = Organization.objects.create(name="ShapOrg", slug="shaporg")
    hr = User.objects.create_user(
        email="hr@shap.org",
        password="Password123!",
        first_name="Sonia",
        last_name="HR",
        role=UserRole.HR_MANAGER,
        organization=org,
    )
    Employee.objects.create(
        organization=org,
        first_name="Toby",
        last_name="Dev",
        email="toby@shap.org",
        employee_code="EMP-SH1",
    )

    client = APIClient()
    client.force_authenticate(user=hr)

    r1 = client.get("/api/v1/analytics/explainability/?target=training")
    assert r1.status_code == 200
    assert r1.data["explainer"] == "shap.TreeExplainer"
    assert len(r1.data["explanations"]) == 1

    r2 = client.get("/api/v1/analytics/explainability/?target=forecast")
    assert r2.status_code == 200
    assert r2.data["model"] == "XGBRegressor"
    assert len(r2.data["explanations"]) >= 1
