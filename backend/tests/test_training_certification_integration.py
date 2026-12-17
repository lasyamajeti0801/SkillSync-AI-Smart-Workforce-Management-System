"""Integration tests for Phase 7 training, learning path, recommendation, and certification tenant isolation."""

from datetime import timedelta

import pytest
from apps.accounts.models import User, UserRole
from apps.certifications.models import Certification, VerificationStatus
from apps.employees.models import Employee
from apps.organizations.models import Organization
from apps.skills.models import Skill
from apps.training.models import TrainingCourse
from django.utils import timezone
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_cross_tenant_isolation_for_training_and_certifications():
    org_a = Organization.objects.create(name="LearnA", slug="learna")
    org_b = Organization.objects.create(name="LearnB", slug="learnb")

    coord_b = User.objects.create_user(
        email="coord@learnb.org",
        password="Password123!",
        first_name="Coord",
        last_name="B",
        role=UserRole.TRAINING_COORDINATOR,
        organization=org_b,
    )
    emp_user_a = User.objects.create_user(
        email="emp@learna.org",
        password="Password123!",
        first_name="Ada",
        last_name="A",
        role=UserRole.EMPLOYEE,
        organization=org_a,
    )
    emp_a = Employee.objects.create(
        organization=org_a,
        user=emp_user_a,
        first_name="Ada",
        last_name="A",
        email="emp@learna.org",
        employee_code="EMP-LA1",
    )
    py_a = Skill.objects.create(organization=org_a, name="Python", normalized_name="python")
    course_a = TrainingCourse.objects.create(
        organization=org_a,
        title="Org A Internal Python",
        code="CRS-ORGA",
        target_proficiency=4,
    )
    course_a.target_skills.add(py_a)

    cert_a = Certification.objects.create(
        organization=org_a,
        employee=emp_a,
        name="Python Security Cert",
        issuing_organization="SecInst",
        expiry_date=timezone.now().date() + timedelta(days=15),
        verification_status=VerificationStatus.PENDING,
    )

    client = APIClient()

    # Cross-tenant coordinator cannot access Org A course or verify Org A certification
    client.force_authenticate(user=coord_b)
    assert client.get(f"/api/v1/training/courses/{course_a.id}/").status_code == 404
    assert (
        client.post(
            f"/api/v1/certifications/{cert_a.id}/verify/",
            {"decision": "verified"},
            format="json",
        ).status_code
        == 404
    )

    # Org A employee gets recommendations -> enrolls -> completes -> uploads another cert
    client.force_authenticate(user=emp_user_a)
    recs = client.get("/api/v1/training/recommendations/")
    assert recs.status_code == 200
    assert any(r["code"] == "CRS-ORGA" for r in recs.data["recommendations"])

    enr = client.post(
        "/api/v1/training/enrollments/", {"course": str(course_a.id)}, format="json"
    )
    assert enr.status_code == 201
    comp = client.post(
        f"/api/v1/training/enrollments/{enr.data['id']}/progress/",
        {"progress_percentage": 100},
        format="json",
    )
    assert comp.status_code == 200
    assert comp.data["status"] == "completed"
