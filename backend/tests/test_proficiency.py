"""Tests for 5-tier proficiency rubric API and score-to-level mapping."""

import pytest
from apps.accounts.models import UserRole
from apps.skills.proficiency import get_proficiency_label, level_from_assessment_score
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


def test_proficiency_helpers():
    assert get_proficiency_label(1) == "Novice"
    assert get_proficiency_label(5) == "Expert"
    assert level_from_assessment_score(50) == 1
    assert level_from_assessment_score(75) == 3
    assert level_from_assessment_score(95) == 5


@pytest.mark.django_db
def test_proficiency_rubric_endpoint():
    user = User.objects.create_user(
        email="emp@rubric.io", password="Password123!", role=UserRole.EMPLOYEE
    )
    client = APIClient()
    client.force_authenticate(user=user)
    resp = client.get(reverse("skill-proficiency-levels"))
    assert resp.status_code == 200
    levels = resp.json()["levels"]
    assert len(levels) == 5
    assert levels[0]["label"] == "Novice"
    assert levels[4]["label"] == "Expert"
