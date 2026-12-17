"""Tests for performance KPIs, goal progress synchronization, and human review cycles."""

import pytest
from apps.accounts.models import User, UserRole
from apps.employees.models import Employee
from apps.organizations.models import Organization
from apps.performance.models import GoalStatus, ReviewStatus
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_performance_goals_and_human_review_workflow():
    org = Organization.objects.create(name="PerfOrg", slug="perforg")
    mgr = User.objects.create_user(
        email="mgr@perf.org",
        password="Password123!",
        first_name="Pat",
        last_name="Manager",
        role=UserRole.PROJECT_MANAGER,
        organization=org,
    )
    emp_user = User.objects.create_user(
        email="emp@perf.org",
        password="Password123!",
        first_name="Dana",
        last_name="Dev",
        role=UserRole.EMPLOYEE,
        organization=org,
    )
    emp = Employee.objects.create(
        organization=org,
        user=emp_user,
        first_name="Dana",
        last_name="Dev",
        email="emp@perf.org",
        employee_code="EMP-P1",
    )

    client = APIClient()
    client.force_authenticate(user=mgr)
    kpi = client.post(
        "/api/v1/performance/indicators/",
        {"name": "Sprint Velocity", "code": "KPI-VEL", "unit": "pts", "target_threshold": 40},
        format="json",
    )
    assert kpi.status_code == 201

    goal = client.post(
        "/api/v1/performance/goals/",
        {
            "employee": str(emp.id),
            "indicator": kpi.data["id"],
            "title": "Deliver Auth Hardening",
            "target_value": 100,
            "current_value": 100,
        },
        format="json",
    )
    assert goal.status_code == 201
    assert goal.data["status"] == GoalStatus.ACHIEVED
    assert goal.data["progress_percentage"] == 100

    review = client.post(
        "/api/v1/performance/reviews/",
        {"employee": str(emp.id), "review_period": "2026-Q4"},
        format="json",
    )
    assert review.status_code == 201
    rid = review.data["id"]

    # Employee submits self-assessment
    client.force_authenticate(user=emp_user)
    self_resp = client.post(
        f"/api/v1/performance/reviews/{rid}/submit-self/",
        {"self_assessment_notes": "Shipped multi-tenant auth cleanly.", "self_rating": 5},
        format="json",
    )
    assert self_resp.status_code == 200
    assert self_resp.data["status"] == ReviewStatus.SELF_SUBMITTED

    # Manager submits review feedback
    client.force_authenticate(user=mgr)
    mgr_resp = client.post(
        f"/api/v1/performance/reviews/{rid}/submit-manager/",
        {"manager_feedback": "Strong delivery across backend sprints.", "manager_rating": 4},
        format="json",
    )
    assert mgr_resp.status_code == 200
    assert mgr_resp.data["status"] == ReviewStatus.FINALIZED
    assert mgr_resp.data["overall_score"] > 80.0
