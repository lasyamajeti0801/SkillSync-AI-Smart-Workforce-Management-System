"""Tests for certification expiry detection, status updates, and reminder dispatch."""

from datetime import timedelta

import pytest
from apps.accounts.models import User, UserRole
from apps.certifications.models import Certification, VerificationStatus
from apps.employees.models import Employee
from apps.organizations.models import Organization
from django.utils import timezone
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_expiring_certifications_and_reminder_dispatch(mailoutbox):
    org = Organization.objects.create(name="RemindOrg", slug="remindorg")
    hr = User.objects.create_user(
        email="hr@remind.org",
        password="Password123!",
        first_name="Robin",
        last_name="HR",
        role=UserRole.HR_MANAGER,
        organization=org,
    )
    emp = Employee.objects.create(
        organization=org,
        first_name="Devon",
        last_name="Cloud",
        email="devon@remind.org",
        employee_code="EMP-951",
    )
    today = timezone.now().date()
    expiring = Certification.objects.create(
        organization=org,
        employee=emp,
        name="CKA Kubernetes",
        issuing_organization="CNCF",
        expiry_date=today + timedelta(days=10),
        verification_status=VerificationStatus.VERIFIED,
    )
    overdue = Certification.objects.create(
        organization=org,
        employee=emp,
        name="Legacy Cert",
        issuing_organization="OldOrg",
        expiry_date=today - timedelta(days=3),
        verification_status=VerificationStatus.VERIFIED,
    )

    client = APIClient()
    client.force_authenticate(user=hr)

    list_exp = client.get("/api/v1/certifications/expiring/?days=30")
    assert list_exp.status_code == 200
    assert list_exp.data["count"] == 1
    assert list_exp.data["results"][0]["id"] == str(expiring.id)

    send_resp = client.post(
        "/api/v1/certifications/send-reminders/", {"days_ahead": 30}, format="json"
    )
    assert send_resp.status_code == 200
    assert send_resp.data["expired_marked"] == 1
    assert send_resp.data["reminders_sent"] == 1
    assert len(mailoutbox) == 1

    overdue.refresh_from_db()
    assert overdue.verification_status == VerificationStatus.EXPIRED

    # Second immediate call skips duplicate reminder within 7-day cooldown
    second_resp = client.post(
        "/api/v1/certifications/send-reminders/", {"days_ahead": 30}, format="json"
    )
    assert second_resp.data["reminders_sent"] == 0
