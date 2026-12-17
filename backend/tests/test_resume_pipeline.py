"""End-to-end tests for resume upload parsing, skill normalization, and employee verification."""

import io

import pytest
from apps.accounts.models import UserRole
from apps.employees.models import Employee
from apps.organizations.models import Organization
from apps.skills.models import EmployeeSkill, SkillSource
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from docx import Document
from rest_framework.test import APIClient

from ai_engine.resume_parser.normalizer import normalize_skill_name

User = get_user_model()


def test_skill_normalization_aliases_and_fuzzy_match():
    assert normalize_skill_name("k8s") == "Kubernetes"
    assert normalize_skill_name("sklearn") == "Scikit-learn"
    assert normalize_skill_name("postgres") == "PostgreSQL"
    assert normalize_skill_name("TypeScrpt") == "TypeScript"


@pytest.mark.django_db
def test_resume_upload_parses_docx_and_verify_syncs_skills(tmp_path, settings):
    settings.MEDIA_ROOT = tmp_path
    org = Organization.objects.create(name="Pipeline Org", contact_email="hr@pipe.io")
    emp_user = User.objects.create_user(
        email="dev@pipe.io", password="Password123!", role=UserRole.EMPLOYEE, organization=org
    )
    emp = Employee.objects.create(
        organization=org,
        user=emp_user,
        first_name="Kiran",
        last_name="Verma",
        email="dev@pipe.io",
        job_title="ML Engineer",
    )

    doc = Document()
    doc.add_paragraph("M.Sc. Data Science | 5 years of experience")
    doc.add_paragraph("Skills: Python, drf, k8s, PyTorch, PostgreSQL")
    buf = io.BytesIO()
    doc.save(buf)

    client = APIClient()
    client.force_authenticate(user=emp_user)
    upload = SimpleUploadedFile(
        "kiran_cv.docx",
        buf.getvalue(),
        content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )
    up_resp = client.post(
        reverse("employee-upload-resume", args=[emp.id]), {"file": upload}, format="multipart"
    )
    assert up_resp.status_code == 201
    parsed = up_resp.json()["parsed_payload"]
    extracted_names = {s["name"] for s in parsed["skills"]}
    assert {"Python", "Django", "Kubernetes", "PyTorch", "PostgreSQL"}.issubset(extracted_names)
    assert parsed["estimated_years_experience"] == 5.0

    verify_resp = client.post(
        reverse("employee-verify-resume", args=[emp.id]),
        {
            "resume_id": up_resp.json()["id"],
            "skills": ["Python", "Kubernetes", "PyTorch"],
            "highest_qualification": "M.Sc. Data Science",
        },
        format="json",
    )
    assert verify_resp.status_code == 200
    assert verify_resp.json()["verification_status"] == "verified"
    assert verify_resp.json()["synced_skills_count"] == 3
    assert EmployeeSkill.objects.filter(employee=emp, source=SkillSource.RESUME_AI).count() == 3
