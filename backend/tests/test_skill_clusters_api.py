"""API tests for K-Means employee skill clustering endpoint."""

import pytest
from apps.accounts.models import User, UserRole
from apps.employees.models import Employee
from apps.organizations.models import Organization
from apps.skills.models import EmployeeSkill, Skill
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_skill_clusters_endpoint_groups_employees_and_enforces_rbac():
    org = Organization.objects.create(name="ClustOrg", slug="clustorg")
    hr = User.objects.create_user(
        email="hr@clust.org",
        password="Password123!",
        first_name="HR",
        last_name="Lead",
        role=UserRole.HR_MANAGER,
        organization=org,
    )
    emp_user = User.objects.create_user(
        email="emp@clust.org",
        password="Password123!",
        first_name="Solo",
        last_name="Dev",
        role=UserRole.EMPLOYEE,
        organization=org,
    )
    py = Skill.objects.create(organization=org, name="Python", normalized_name="python")
    react = Skill.objects.create(organization=org, name="React", normalized_name="react")

    for i, (sk, lvl) in enumerate([(py, 5), (py, 4), (react, 5)], start=1):
        emp = Employee.objects.create(
            organization=org,
            first_name=f"Emp{i}",
            last_name="Test",
            email=f"e{i}@clust.org",
            employee_code=f"EMP-C{i}",
            years_of_experience=3 + i,
        )
        EmployeeSkill.objects.create(organization=org, employee=emp, skill=sk, proficiency_level=lvl)

    client = APIClient()
    client.force_authenticate(user=emp_user)
    assert client.get("/api/v1/analytics/skill-clusters/").status_code == 403

    client.force_authenticate(user=hr)
    resp = client.get("/api/v1/analytics/skill-clusters/?k=2")
    assert resp.status_code == 200
    assert resp.data["n_clusters"] == 2
    assert len(resp.data["clusters"]) == 2
    assert len(resp.data["assignments"]) == 3
