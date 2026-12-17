"""Tests for secure PDF/DOCX resume upload, magic byte verification, and ownership RBAC."""

import pytest
from apps.accounts.models import UserRole
from apps.employees.models import Employee, ResumeDocument
from apps.organizations.models import Organization
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_secure_resume_upload_validates_signature_and_ownership(tmp_path, settings):
    settings.MEDIA_ROOT = tmp_path
    org = Organization.objects.create(name="Resume Org", contact_email="hr@resume.io")
    emp_user = User.objects.create_user(
        email="emp@resume.io", password="Password123!", role=UserRole.EMPLOYEE, organization=org
    )
    other_user = User.objects.create_user(
        email="other@resume.io", password="Password123!", role=UserRole.EMPLOYEE, organization=org
    )
    emp = Employee.objects.create(
        organization=org,
        user=emp_user,
        first_name="Maya",
        last_name="S",
        email="emp@resume.io",
        job_title="Engineer",
    )

    client = APIClient()
    client.force_authenticate(user=emp_user)

    # Spoofed PDF bytes rejected
    spoof = SimpleUploadedFile("fake.pdf", b"NOT_A_PDF", content_type="application/pdf")
    bad_resp = client.post(
        reverse("employee-upload-resume", args=[emp.id]), {"file": spoof}, format="multipart"
    )
    assert bad_resp.status_code == 400

    # Valid PDF header accepted
    valid_pdf = SimpleUploadedFile(
        "cv.pdf", b"%PDF-1.4 sample content", content_type="application/pdf"
    )
    ok_resp = client.post(
        reverse("employee-upload-resume", args=[emp.id]), {"file": valid_pdf}, format="multipart"
    )
    assert ok_resp.status_code == 201
    assert ok_resp.json()["file_type"] == "pdf"
    assert ResumeDocument.objects.filter(employee=emp).count() == 1

    # Other employee cannot upload to Maya's record
    client.force_authenticate(user=other_user)
    deny = client.post(
        reverse("employee-upload-resume", args=[emp.id]),
        {"file": SimpleUploadedFile("x.pdf", b"%PDF-1.4 x", content_type="application/pdf")},
        format="multipart",
    )
    assert deny.status_code == 403
