"""Tests for password reset request/confirm and authenticated password change."""

from datetime import timedelta

import pytest
from apps.accounts.models import PasswordResetToken, UserRole, UserSession
from django.contrib.auth import get_user_model
from django.core import mail
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_password_reset_request_confirm_and_single_use(settings):
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    user = User.objects.create_user(
        email="reset@demo.io",
        password="OldPassword123!",
        role=UserRole.EMPLOYEE,
    )
    client = APIClient()
    login_resp = client.post(
        reverse("auth-login"),
        {"email": "reset@demo.io", "password": "OldPassword123!"},
        format="json",
    )
    assert login_resp.status_code == 200

    req_resp = client.post(
        reverse("auth-password-reset-request"),
        {"email": "reset@demo.io"},
        format="json",
    )
    assert req_resp.status_code == 200
    assert len(mail.outbox) == 1
    raw_token = mail.outbox[0].body.split(": ")[-1].strip()

    confirm_resp = client.post(
        reverse("auth-password-reset-confirm"),
        {"token": raw_token, "new_password": "NewStrongPassword456!"},
        format="json",
    )
    assert confirm_resp.status_code == 200

    user.refresh_from_db()
    assert user.check_password("NewStrongPassword456!")
    assert UserSession.objects.filter(user=user, is_revoked=False).count() == 0

    # Token cannot be reused
    reuse_resp = client.post(
        reverse("auth-password-reset-confirm"),
        {"token": raw_token, "new_password": "AnotherPassword789!"},
        format="json",
    )
    assert reuse_resp.status_code == 400


@pytest.mark.django_db
def test_expired_reset_token_and_authenticated_password_change():
    user = User.objects.create_user(
        email="change@demo.io",
        password="StartPassword123!",
        role=UserRole.EMPLOYEE,
    )
    token_obj, raw_token = PasswordResetToken.generate_for_user(user)
    token_obj.expires_at = timezone.now() - timedelta(minutes=1)
    token_obj.save(update_fields=["expires_at"])

    client = APIClient()
    expired_resp = client.post(
        reverse("auth-password-reset-confirm"),
        {"token": raw_token, "new_password": "NewStrongPassword456!"},
        format="json",
    )
    assert expired_resp.status_code == 400

    client.force_authenticate(user=user)
    change_resp = client.post(
        reverse("auth-password-change"),
        {"current_password": "StartPassword123!", "new_password": "UpdatedPassword789!"},
        format="json",
    )
    assert change_resp.status_code == 200
    user.refresh_from_db()
    assert user.check_password("UpdatedPassword789!")
