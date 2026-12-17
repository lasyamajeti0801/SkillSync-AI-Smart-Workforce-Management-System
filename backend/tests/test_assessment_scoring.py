"""Tests for timed assessment start/submit scoring, history, and skill proficiency upgrades."""

from datetime import timedelta

import pytest
from apps.accounts.models import UserRole
from apps.assessments.models import AssessmentAttempt, AssessmentQuestion, SkillAssessment
from apps.employees.models import Employee
from apps.organizations.models import Organization
from apps.skills.models import EmployeeSkill, Skill
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_assessment_start_submit_auto_scores_and_upgrades_proficiency():
    org = Organization.objects.create(name="Score Org", contact_email="hr@score.io")
    emp_user = User.objects.create_user(
        email="alice@score.io", password="Password123!", role=UserRole.EMPLOYEE, organization=org
    )
    emp = Employee.objects.create(
        organization=org,
        user=emp_user,
        first_name="Alice",
        last_name="Kim",
        email="alice@score.io",
        job_title="ML Engineer",
    )
    skill = Skill.objects.create(organization=org, name="PyTorch")
    assessment = SkillAssessment.objects.create(
        organization=org,
        title="PyTorch Certification Check",
        skill=skill,
        duration_minutes=15,
        passing_score_percentage=70,
    )
    q1 = AssessmentQuestion.objects.create(
        organization=org,
        assessment=assessment,
        prompt="Which module holds neural layers?",
        options=["torch.nn", "torch.io"],
        correct_option_index=0,
        points=2,
    )
    q2 = AssessmentQuestion.objects.create(
        organization=org,
        assessment=assessment,
        prompt="Which method computes gradients?",
        options=["forward()", "backward()"],
        correct_option_index=1,
        points=2,
    )

    client = APIClient()
    client.force_authenticate(user=emp_user)
    start_resp = client.post(reverse("assessment-start", args=[assessment.id]))
    assert start_resp.status_code == 201
    attempt_id = start_resp.json()["attempt"]["id"]

    submit_resp = client.post(
        reverse("assessment-submit", args=[assessment.id]),
        {"attempt_id": attempt_id, "answers": {str(q1.id): 0, str(q2.id): 1}},
        format="json",
    )
    assert submit_resp.status_code == 200
    assert submit_resp.json()["score_percentage"] == 100.0
    assert submit_resp.json()["passed"] is True

    emp_skill = EmployeeSkill.objects.get(organization=org, employee=emp, skill=skill)
    assert emp_skill.verified_by_assessment is True
    assert emp_skill.proficiency_level == 5

    hist_resp = client.get(reverse("assessment-history"))
    assert hist_resp.status_code == 200
    assert hist_resp.json()["count"] == 1

    # Expired attempt fails pass gate
    expired = AssessmentAttempt.objects.create(
        organization=org,
        assessment=assessment,
        employee=emp,
        expires_at=emp.created_at - timedelta(minutes=5),
    )
    exp_resp = client.post(
        reverse("assessment-submit", args=[assessment.id]),
        {"attempt_id": str(expired.id), "answers": {str(q1.id): 0, str(q2.id): 1}},
        format="json",
    )
    assert exp_resp.status_code == 200
    assert exp_resp.json()["status"] == "expired"
    assert exp_resp.json()["passed"] is False
