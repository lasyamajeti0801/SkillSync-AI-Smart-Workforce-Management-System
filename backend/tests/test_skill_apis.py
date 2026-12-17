"""Tests for SkillCategory and Skill management APIs, alias resolution, and seeding."""

import pytest
from apps.accounts.models import UserRole
from apps.organizations.models import Organization
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_skill_catalog_seed_search_and_alias_resolve():
    org = Organization.objects.create(name="Catalog Co", contact_email="hr@cat.io")
    hr = User.objects.create_user(
        email="hr@cat.io", password="Password123!", role=UserRole.HR_MANAGER, organization=org
    )
    client = APIClient()
    client.force_authenticate(user=hr)

    seed_resp = client.post(reverse("skill-seed-defaults"))
    assert seed_resp.status_code == 200
    assert seed_resp.json()["created_skills"] >= 10

    resolve_resp = client.get(reverse("skill-resolve"), {"q": "k8s"})
    assert resolve_resp.status_code == 200
    assert resolve_resp.json()["match"]["name"] == "Kubernetes"

    soft_resp = client.get(reverse("skill-list"), {"skill_type": "soft"})
    assert soft_resp.status_code == 200
    assert soft_resp.json()["count"] >= 2
