"""Tests for certification uploads, file validation, verification workflow, and reports."""

import pytest
from apps.accounts.models import User, UserRole
from apps.certifications.models import VerificationStatus
from apps.employees.models import Employee
from apps.organizations.models import Organization
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_certification_upload_verification_and_report():
    org = Organization.objects.create(name="CertOrg", slug="certorg")
    hr = User.objects.create_user(
        email="hr@cert.org",
        password="Password123!",
        first_name="Hannah",
        last_name="HR",
        role=UserRole.HR_MANAGER,
        organization=org,
    )
    emp_user = User.objects.create_user(
        email="dev@cert.org",
        password="Password123!",
        first_name="Eli",
        last_name="Dev",
        role=UserRole.EMPLOYEE,
        organization=org,
    )
    Employee.objects.create(
        organization=org,
        user=emp_user,
        first_name="Eli",
        last_name="Dev",
        email="dev@cert.org",
        employee_code="EMP-901",
    )

    client = APIClient()
    client.force_authenticate(user=emp_user)

    # Disallow unsafe executable upload
    bad_file = SimpleUploadedFile("malware.exe", b"MZ...", content_type="application/octet-stream")
    bad_resp = client.post(
        "/api/v1/certifications/",
        {
            "name": "Bad Cert",
            "issuing_organization": "Bad",
            "certificate_file": bad_file,
        },
        format="multipart",
    )
    assert bad_resp.status_code == 400

    # Valid PDF upload succeeds
    pdf_file = SimpleUploadedFile("aws.pdf", b"%PDF-1.4\n%%EOF", content_type="application/pdf")
    ok_resp = client.post(
        "/api/v1/certifications/",
        {
            "name": "AWS Solutions Architect",
            "issuing_organization": "Amazon Web Services",
            "credential_id": "AWS-SA-99",
            "certificate_file": pdf_file,
        },
        format="multipart",
    )
    assert ok_resp.status_code == 201
    cert_id = ok_resp.data["id"]

    # Employee cannot self-verify
    assert (
        client.post(
            f"/api/v1/certifications/{cert_id}/verify/",
            {"decision": "verified"},
            format="json",
        ).status_code
        == 403
    )

    # HR verifies certification
    client.force_authenticate(user=hr)
    verify_resp = client.post(
        f"/api/v1/certifications/{cert_id}/verify/",
        {"decision": "verified", "notes": "Validated credential ID"},
        format="json",
    )
    assert verify_resp.status_code == 200
    assert verify_resp.data["verification_status"] == VerificationStatus.VERIFIED

    report = client.get("/api/v1/certifications/report/")
    assert report.status_code == 200
    assert report.data["verified"] == 1
