"""API tests for personalized content-based training recommendations."""

import pytest
from apps.accounts.models import User, UserRole
from apps.employees.models import Employee
from apps.organizations.models import Organization
from apps.projects.models import Project, ProjectSkillRequirement
from apps.skills.models import EmployeeSkill, Skill
from apps.training.models import TrainingCourse
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_training_recommendations_rank_gap_matching_course_first():
    org = Organization.objects.create(name="RecOrg", slug="recorg")
    user = User.objects.create_user(
        email="dev@rec.org",
        password="Password123!",
        first_name="Liam",
        last_name="Cole",
        role=UserRole.EMPLOYEE,
        organization=org,
    )
    emp = Employee.objects.create(
        organization=org,
        user=user,
        first_name="Liam",
        last_name="Cole",
        email="dev@rec.org",
        employee_code="EMP-601",
    )
    k8s = Skill.objects.create(organization=org, name="Kubernetes", normalized_name="kubernetes")
    sql = Skill.objects.create(organization=org, name="PostgreSQL", normalized_name="postgresql")
    EmployeeSkill.objects.create(organization=org, employee=emp, skill=sql, proficiency_level=5)

    proj = Project.objects.create(organization=org, name="Cloud Migration", code="PRJ-CM")
    ProjectSkillRequirement.objects.create(
        organization=org, project=proj, skill=k8s, minimum_proficiency=4, is_mandatory=True
    )

    k8s_course = TrainingCourse.objects.create(
        organization=org,
        title="Kubernetes Production Mastery",
        code="CRS-K8S",
        category="DevOps",
        description="Cluster scaling and container orchestration",
    )
    k8s_course.target_skills.add(k8s)

    sql_course = TrainingCourse.objects.create(
        organization=org,
        title="PostgreSQL Basics",
        code="CRS-SQL",
        category="Database",
    )
    sql_course.target_skills.add(sql)

    client = APIClient()
    client.force_authenticate(user=user)
    resp = client.get("/api/v1/training/recommendations/")
    assert resp.status_code == 200
    recs = resp.data["recommendations"]
    assert len(recs) >= 2
    assert recs[0]["code"] == "CRS-K8S"
    assert "Kubernetes" in recs[0]["addressed_gaps"]
