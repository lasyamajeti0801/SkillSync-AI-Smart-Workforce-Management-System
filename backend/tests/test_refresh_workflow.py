"""Tests for JWT refresh token rotation, reuse rejection, and session revocation."""

import pytest
from apps.accounts.models import UserRole
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_refresh_token_rotation_and_replay_rejection():
    User.objects.create_user(
        email="pm@demo.io",
        password="StrongPassword123!",
        role=UserRole.PROJECT_MANAGER,
    )
    client = APIClient()
    login_resp = client.post(
        reverse("auth-login"),
        {"email": "pm@demo.io", "password": "StrongPassword123!"},
        format="json",
    )
    tokens = login_resp.json()

    refresh_resp = client.post(
        reverse("auth-refresh"),
        {"refresh": tokens["refresh"]},
        format="json",
    )
    assert refresh_resp.status_code == 200
    rotated = refresh_resp.json()
    assert rotated["access"] != tokens["access"]
    assert rotated["refresh"] != tokens["refresh"]

    # Replaying the rotated old refresh token must fail
    replay_resp = client.post(
        reverse("auth-refresh"),
        {"refresh": tokens["refresh"]},
        format="json",
    )
    assert replay_resp.status_code == 401


@pytest.mark.django_db
def test_session_list_and_revoke_blocks_subsequent_refresh():
    User.objects.create_user(
        email="emp@demo.io",
        password="StrongPassword123!",
        role=UserRole.EMPLOYEE,
    )
    client = APIClient()
    login_resp = client.post(
        reverse("auth-login"),
        {"email": "emp@demo.io", "password": "StrongPassword123!"},
        format="json",
    )
    tokens = login_resp.json()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")

    sessions_resp = client.get(reverse("auth-sessions"))
    assert sessions_resp.status_code == 200
    session_id = sessions_resp.json()["results"][0]["id"]

    revoke_resp = client.post(reverse("auth-session-revoke", args=[session_id]))
    assert revoke_resp.status_code == 200

    refresh_resp = client.post(
        reverse("auth-refresh"),
        {"refresh": tokens["refresh"]},
        format="json",
    )
    assert refresh_resp.status_code == 401
