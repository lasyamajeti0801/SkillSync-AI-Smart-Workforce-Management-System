"""API tests for constraint-based project resource allocation optimization."""

import pytest
from apps.accounts.models import User, UserRole
from apps.employees.models import Employee
from apps.organizations.models import Organization
from apps.projects.models import Project, ProjectPriority, ProjectSkillRequirement, ProjectStatus
from apps.skills.models import EmployeeSkill, Skill
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_optimize_allocations_endpoint_returns_feasible_plan():
    org = Organization.objects.create(name="OptOrg", slug="optorg")
    pm = User.objects.create_user(
        email="pm@opt.org",
        password="Password123!",
        first_name="Opt",
        last_name="Manager",
        role=UserRole.PROJECT_MANAGER,
        organization=org,
    )
    e1 = Employee.objects.create(
        organization=org,
        first_name="Dev",
        last_name="One",
        email="d1@opt.org",
        employee_code="EMP-201",
        availability_percentage=80,
    )
    py = Skill.objects.create(organization=org, name="Python", normalized_name="python")
    EmployeeSkill.objects.create(organization=org, employee=e1, skill=py, proficiency_level=5)

    p1 = Project.objects.create(
        organization=org,
        name="Priority Build",
        code="PRJ-OPT1",
        status=ProjectStatus.ACTIVE,
        priority=ProjectPriority.CRITICAL,
        project_manager=pm,
    )
    ProjectSkillRequirement.objects.create(
        organization=org, project=p1, skill=py, minimum_proficiency=4, required_headcount=1
    )

    client = APIClient()
    client.force_authenticate(user=pm)
    resp = client.post("/api/v1/projects/optimize-allocations/", {}, format="json")
    assert resp.status_code == 200
    assert resp.data["advisory_only"] is True
    assert resp.data["status"] in ("OPTIMAL", "FEASIBLE")
    assert len(resp.data["allocations"]) >= 1
    assert resp.data["allocations"][0]["employee_id"] == str(e1.id)
