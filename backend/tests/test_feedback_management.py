"""Tests for employee/manager feedback, anonymous masking, surveys, and feedback analytics."""

import pytest
from apps.accounts.models import User, UserRole
from apps.employees.models import Employee
from apps.organizations.models import Organization
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_feedback_submission_analytics_and_surveys():
    org = Organization.objects.create(name="FbOrg", slug="fborg")
    hr = User.objects.create_user(
        email="hr@fb.org",
        password="Password123!",
        first_name="Holly",
        last_name="HR",
        role=UserRole.HR_MANAGER,
        organization=org,
    )
    emp_user = User.objects.create_user(
        email="emp@fb.org",
        password="Password123!",
        first_name="Leo",
        last_name="Staff",
        role=UserRole.EMPLOYEE,
        organization=org,
    )
    emp = Employee.objects.create(
        organization=org,
        user=emp_user,
        first_name="Leo",
        last_name="Staff",
        email="emp@fb.org",
        employee_code="EMP-F1",
    )

    client = APIClient()
    client.force_authenticate(user=emp_user)
    fb = client.post(
        "/api/v1/performance/feedback/",
        {
            "recipient_employee": str(emp.id),
            "category": "peer",
            "rating": 5,
            "comments": "Helpful mentoring on Django REST APIs.",
            "is_anonymous": True,
        },
        format="json",
    )
    assert fb.status_code == 201
    assert fb.data["sender_name"] == "Anonymous"

    analytics = client.get("/api/v1/performance/feedback/analytics/")
    assert analytics.status_code == 200
    assert analytics.data["total_entries"] == 1
    assert analytics.data["average_rating"] == 5.0

    # HR configures survey; employee submits response
    client.force_authenticate(user=hr)
    survey = client.post(
        "/api/v1/performance/surveys/",
        {
            "title": "Q4 Culture Pulse",
            "questions": ["How clear are sprint priorities?"],
        },
        format="json",
    )
    assert survey.status_code == 201

    client.force_authenticate(user=emp_user)
    resp = client.post(
        f"/api/v1/performance/surveys/{survey.data['id']}/respond/",
        {"answers": {"q1": "Very clear"}, "overall_satisfaction": 5},
        format="json",
    )
    assert resp.status_code == 201
    assert resp.data["overall_satisfaction"] == 5
