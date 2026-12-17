"""API tests for Random Forest training requirement predictions."""

import pytest
from apps.accounts.models import User, UserRole
from apps.employees.models import Employee
from apps.organizations.models import Organization
from apps.projects.models import Project, ProjectSkillRequirement
from apps.skills.models import EmployeeSkill, Skill
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_training_predictions_endpoint_identifies_high_gap_employee():
    org = Organization.objects.create(name="PredOrg", slug="predorg")
    coord = User.objects.create_user(
        email="coord@pred.org",
        password="Password123!",
        first_name="Train",
        last_name="Coord",
        role=UserRole.TRAINING_COORDINATOR,
        organization=org,
    )
    emp_low = Employee.objects.create(
        organization=org,
        first_name="Junior",
        last_name="Gap",
        email="jr@pred.org",
        employee_code="EMP-PR1",
        years_of_experience=1,
    )
    emp_high = Employee.objects.create(
        organization=org,
        first_name="Senior",
        last_name="Pro",
        email="sr@pred.org",
        employee_code="EMP-PR2",
        years_of_experience=7,
    )
    sk = Skill.objects.create(organization=org, name="Python", normalized_name="python")
    EmployeeSkill.objects.create(organization=org, employee=emp_low, skill=sk, proficiency_level=1)
    EmployeeSkill.objects.create(
        organization=org,
        employee=emp_high,
        skill=sk,
        proficiency_level=5,
        verified_by_assessment=True,
    )
    proj = Project.objects.create(organization=org, name="Build", code="PRJ-P1")
    ProjectSkillRequirement.objects.create(
        organization=org, project=proj, skill=sk, minimum_proficiency=4, is_mandatory=True
    )

    client = APIClient()
    client.force_authenticate(user=coord)
    resp = client.get("/api/v1/analytics/training-predictions/")
    assert resp.status_code == 200
    assert resp.data["model"] == "RandomForestClassifier"
    assert resp.data["evaluation"]["is_synthetic_baseline"] is True
    preds = resp.data["predictions"]
    assert preds[0]["employee_id"] == str(emp_low.id)
    assert preds[0]["training_need_probability"] > preds[1]["training_need_probability"]
