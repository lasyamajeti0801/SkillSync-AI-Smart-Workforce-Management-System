"""Tests for SkillAssessment, AssessmentQuestion, and AssessmentAttempt models."""

from datetime import timedelta

import pytest
from apps.assessments.models import (
    AssessmentAttempt,
    AssessmentQuestion,
    AttemptStatus,
    SkillAssessment,
)
from apps.employees.models import Employee
from apps.organizations.models import Organization
from apps.skills.models import Skill
from django.utils import timezone


@pytest.mark.django_db
def test_assessment_question_and_attempt_models():
    org = Organization.objects.create(name="Assess Org", contact_email="hr@assess.io")
    skill = Skill.objects.create(organization=org, name="Python")
    emp = Employee.objects.create(
        organization=org,
        first_name="Tara",
        last_name="Sen",
        email="tara@assess.io",
        job_title="SWE",
    )
    assessment = SkillAssessment.objects.create(
        organization=org,
        title="Python Core Assessment",
        skill=skill,
        duration_minutes=20,
        passing_score_percentage=70,
    )
    q1 = AssessmentQuestion.objects.create(
        organization=org,
        assessment=assessment,
        prompt="Which keyword defines a generator in Python?",
        options=["yield", "return", "async", "lambda"],
        correct_option_index=0,
        points=2,
        order=1,
    )
    attempt = AssessmentAttempt.objects.create(
        organization=org,
        assessment=assessment,
        employee=emp,
        expires_at=timezone.now() + timedelta(minutes=20),
        answers={str(q1.id): 0},
        score_percentage=100.0,
        passed=True,
        status=AttemptStatus.SUBMITTED,
    )
    assert assessment.questions.count() == 1
    assert attempt.passed is True
