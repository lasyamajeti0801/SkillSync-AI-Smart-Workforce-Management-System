"""Integration and tenant-isolation tests for skills, matrix, and assessments."""

import pytest
from apps.accounts.models import UserRole
from apps.assessments.models import AssessmentQuestion, SkillAssessment
from apps.employees.models import Employee
from apps.organizations.models import Organization
from apps.skills.models import EmployeeSkill, Skill, SkillCategory
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_skill_and_assessment_cross_tenant_isolation():
    org_a = Organization.objects.create(name="Skill Tenant A", contact_email="hr@a.io")
    org_b = Organization.objects.create(name="Skill Tenant B", contact_email="hr@b.io")

    hr_a = User.objects.create_user(
        email="hr@a.io", password="Password123!", role=UserRole.HR_MANAGER, organization=org_a
    )
    cat_b = SkillCategory.objects.create(organization=org_b, name="Private Cat")
    skill_b = Skill.objects.create(organization=org_b, category=cat_b, name="Rust")
    assess_b = SkillAssessment.objects.create(organization=org_b, title="Rust Exam", skill=skill_b)

    client = APIClient()
    client.force_authenticate(user=hr_a)

    assert client.get(reverse("skill-detail", args=[skill_b.id])).status_code == 404
    assert client.get(reverse("skill-category-detail", args=[cat_b.id])).status_code == 404
    assert client.get(reverse("assessment-detail", args=[assess_b.id])).status_code == 404
    assert client.post(reverse("assessment-start", args=[assess_b.id])).status_code == 404


@pytest.mark.django_db
def test_assessment_resubmission_rejected_and_high_proficiency_preserved():
    org = Organization.objects.create(name="Proficiency Org", contact_email="hr@prof.io")
    emp_user = User.objects.create_user(
        email="eng@prof.io", password="Password123!", role=UserRole.EMPLOYEE, organization=org
    )
    emp = Employee.objects.create(
        organization=org,
        user=emp_user,
        first_name="Liam",
        last_name="Ng",
        email="eng@prof.io",
        job_title="Staff Engineer",
    )
    skill = Skill.objects.create(organization=org, name="Docker")
    EmployeeSkill.objects.create(organization=org, employee=emp, skill=skill, proficiency_level=5)

    assessment = SkillAssessment.objects.create(
        organization=org,
        title="Docker Basics",
        skill=skill,
        duration_minutes=10,
        passing_score_percentage=50,
    )
    q1 = AssessmentQuestion.objects.create(
        organization=org,
        assessment=assessment,
        prompt="Which command builds an image?",
        options=["docker build", "docker run"],
        correct_option_index=0,
    )
    q2 = AssessmentQuestion.objects.create(
        organization=org,
        assessment=assessment,
        prompt="Which file defines build steps?",
        options=["Dockerfile", "Composefile"],
        correct_option_index=0,
    )

    client = APIClient()
    client.force_authenticate(user=emp_user)
    start_resp = client.post(reverse("assessment-start", args=[assessment.id]))
    attempt_id = start_resp.json()["attempt"]["id"]

    # Score 50% (passes threshold, maps to L1, must NOT downgrade existing L5!)
    sub_resp = client.post(
        reverse("assessment-submit", args=[assessment.id]),
        {"attempt_id": attempt_id, "answers": {str(q1.id): 0, str(q2.id): 1}},
        format="json",
    )
    assert sub_resp.status_code == 200
    assert sub_resp.json()["passed"] is True

    emp_skill = EmployeeSkill.objects.get(organization=org, employee=emp, skill=skill)
    assert emp_skill.proficiency_level == 5
    assert emp_skill.verified_by_assessment is True

    # Resubmission rejected
    dup_resp = client.post(
        reverse("assessment-submit", args=[assessment.id]),
        {"attempt_id": attempt_id, "answers": {str(q1.id): 0, str(q2.id): 0}},
        format="json",
    )
    assert dup_resp.status_code == 400
