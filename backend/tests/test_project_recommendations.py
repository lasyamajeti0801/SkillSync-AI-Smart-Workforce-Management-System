"""Tests for project employee recommendation ranking API."""

import pytest
from apps.accounts.models import User, UserRole
from apps.employees.models import Employee
from apps.organizations.models import Organization
from apps.projects.models import Project, ProjectSkillRequirement
from apps.skills.models import EmployeeSkill, Skill
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_project_recommendations_rank_matching_employee_first():
    org = Organization.objects.create(name="MatchOrg", slug="matchorg")
    manager = User.objects.create_user(
        email="pm@match.org",
        password="Password123!",
        first_name="PM",
        last_name="User",
        role=UserRole.PROJECT_MANAGER,
        organization=org,
    )
    emp_u1 = User.objects.create_user(
        email="py@match.org",
        password="Password123!",
        first_name="Py",
        last_name="Dev",
        role=UserRole.EMPLOYEE,
        organization=org,
    )
    emp_u2 = User.objects.create_user(
        email="hr@match.org",
        password="Password123!",
        first_name="Other",
        last_name="Staff",
        role=UserRole.EMPLOYEE,
        organization=org,
    )
    e1 = Employee.objects.create(
        organization=org,
        user=emp_u1,
        first_name="Py",
        last_name="Dev",
        email="py@match.org",
        employee_code="EMP-101",
        job_title="Backend Engineer",
        years_of_experience=5,
        availability_percentage=90,
    )
    e2 = Employee.objects.create(
        organization=org,
        user=emp_u2,
        first_name="Other",
        last_name="Staff",
        email="hr@match.org",
        employee_code="EMP-102",
        job_title="Analyst",
        years_of_experience=1,
        availability_percentage=40,
    )
    py = Skill.objects.create(organization=org, name="Python", normalized_name="python")
    dj = Skill.objects.create(organization=org, name="Django", normalized_name="django")
    EmployeeSkill.objects.create(organization=org, employee=e1, skill=py, proficiency_level=5)
    EmployeeSkill.objects.create(organization=org, employee=e1, skill=dj, proficiency_level=4)
    EmployeeSkill.objects.create(organization=org, employee=e2, skill=py, proficiency_level=2)

    proj = Project.objects.create(
        organization=org, name="AI Core", code="PRJ-REC", project_manager=manager
    )
    ProjectSkillRequirement.objects.create(
        organization=org, project=proj, skill=py, minimum_proficiency=4, is_mandatory=True
    )
    ProjectSkillRequirement.objects.create(
        organization=org, project=proj, skill=dj, minimum_proficiency=3, is_mandatory=True
    )

    client = APIClient()
    client.force_authenticate(user=manager)
    resp = client.get(f"/api/v1/projects/{proj.id}/recommendations/")
    assert resp.status_code == 200
    assert resp.data["advisory_only"] is True
    recs = resp.data["recommendations"]
    assert len(recs) >= 2
    assert recs[0]["employee_id"] == str(e1.id)
    assert recs[0]["match_score"] > recs[1]["match_score"]
