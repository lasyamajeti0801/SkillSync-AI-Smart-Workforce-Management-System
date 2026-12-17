"""Tests for assessment question management, option validation, and answer-key protection."""

import pytest
from apps.accounts.models import UserRole
from apps.organizations.models import Organization
from apps.skills.models import Skill
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_assessment_question_crud_and_answer_key_protection():
    org = Organization.objects.create(name="Quiz Corp", contact_email="tc@quiz.io")
    tc = User.objects.create_user(
        email="tc@quiz.io",
        password="Password123!",
        role=UserRole.TRAINING_COORDINATOR,
        organization=org,
    )
    emp = User.objects.create_user(
        email="emp@quiz.io", password="Password123!", role=UserRole.EMPLOYEE, organization=org
    )
    skill = Skill.objects.create(organization=org, name="Django")

    client = APIClient()
    client.force_authenticate(user=tc)
    assess_resp = client.post(
        reverse("assessment-list"),
        {"title": "Django REST Basics", "skill": str(skill.id), "duration_minutes": 10},
        format="json",
    )
    assert assess_resp.status_code == 201
    assess_id = assess_resp.json()["id"]

    bad_q = client.post(
        reverse("assessment-questions", args=[assess_id]),
        {"prompt": "Bad Q", "options": ["Only one"], "correct_option_index": 0},
        format="json",
    )
    assert bad_q.status_code == 400

    good_q = client.post(
        reverse("assessment-questions", args=[assess_id]),
        {
            "prompt": "Which class builds model CRUD endpoints in DRF?",
            "options": ["ModelViewSet", "TemplateView", "HttpResponse"],
            "correct_option_index": 0,
            "points": 2,
        },
        format="json",
    )
    assert good_q.status_code == 201
    assert "correct_option_index" in good_q.json()

    # Employees should not see correct_option_index
    client.force_authenticate(user=emp)
    pub_resp = client.get(reverse("assessment-questions", args=[assess_id]))
    assert pub_resp.status_code == 200
    assert "correct_option_index" not in pub_resp.json()[0]
    assert client.get(reverse("assessment-question-list")).status_code == 403
