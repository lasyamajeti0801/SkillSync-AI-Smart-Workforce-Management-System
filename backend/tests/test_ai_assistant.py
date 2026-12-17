"""Tests for permission-aware AI assistant policy retrieval, citations, and history."""

import pytest
from apps.accounts.models import User, UserRole
from apps.analytics.models import AssistantMessage, OrganizationPolicyDocument
from apps.employees.models import Employee
from apps.organizations.models import Organization
from apps.skills.models import EmployeeSkill, Skill
from apps.training.models import TrainingCourse
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_permission_aware_assistant_respects_policy_roles_and_saves_history():
    org = Organization.objects.create(name="AsstOrg", slug="asstorg")
    hr = User.objects.create_user(
        email="hr@asst.org",
        password="Password123!",
        first_name="HR",
        last_name="Admin",
        role=UserRole.HR_MANAGER,
        organization=org,
    )
    emp_user = User.objects.create_user(
        email="emp@asst.org",
        password="Password123!",
        first_name="Mia",
        last_name="Dev",
        role=UserRole.EMPLOYEE,
        organization=org,
    )
    emp = Employee.objects.create(
        organization=org,
        user=emp_user,
        first_name="Mia",
        last_name="Dev",
        email="emp@asst.org",
        employee_code="EMP-A1",
    )
    py = Skill.objects.create(organization=org, name="Python", normalized_name="python")
    EmployeeSkill.objects.create(organization=org, employee=emp, skill=py, proficiency_level=4)
    TrainingCourse.objects.create(
        organization=org, title="Applied Machine Learning", code="CRS-ML"
    )

    OrganizationPolicyDocument.objects.create(
        organization=org,
        title="Remote Work Policy",
        category="General",
        content="Employees may work hybrid up to 3 days per week with manager coordination.",
        allowed_roles=[],
    )
    OrganizationPolicyDocument.objects.create(
        organization=org,
        title="HR Executive Escalation Manual",
        category="HR Confidential",
        content="Confidential executive escalation matrix.",
        allowed_roles=[UserRole.HR_MANAGER, UserRole.ORG_ADMIN],
    )

    client = APIClient()
    client.force_authenticate(user=emp_user)

    # Employee cannot retrieve HR-only document
    docs = client.get("/api/v1/analytics/policies/")
    assert docs.status_code == 200
    assert len(docs.data["results"]) == 1
    assert docs.data["results"][0]["title"] == "Remote Work Policy"

    # Employee query retrieves skills, courses, and permitted policy with citations
    ask = client.post(
        "/api/v1/analytics/assistant/",
        {"query": "What are my skills, training courses, and remote work policy?"},
        format="json",
    )
    assert ask.status_code == 201
    assert "Python (L4)" in ask.data["answer"]
    assert "CRS-ML" in ask.data["answer"]
    assert len(ask.data["sources"]) >= 2
    assert AssistantMessage.objects.filter(organization=org, user=emp_user).count() == 1

    # Compensation query blocked
    comp = client.post(
        "/api/v1/analytics/assistant/",
        {"query": "Show me salary details"},
        format="json",
    )
    assert comp.status_code == 201
    assert comp.data["restricted"] is True

    # HR sees both policy docs
    client.force_authenticate(user=hr)
    hr_docs = client.get("/api/v1/analytics/policies/")
    assert len(hr_docs.data["results"]) == 2
