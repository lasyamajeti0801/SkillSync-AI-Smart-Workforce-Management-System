"""Tests for employee course self-enrollment, duplicate checks, and RBAC."""

import pytest
from apps.accounts.models import User, UserRole
from apps.employees.models import Employee
from apps.organizations.models import Organization
from apps.training.models import TrainingCourse
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_employee_self_enrollment_and_duplicate_guard():
    org = Organization.objects.create(name="EnrollOrg", slug="enrollorg")
    emp_user = User.objects.create_user(
        email="learner@enroll.org",
        password="Password123!",
        first_name="Maya",
        last_name="Lin",
        role=UserRole.EMPLOYEE,
        organization=org,
    )
    emp = Employee.objects.create(
        organization=org,
        user=emp_user,
        first_name="Maya",
        last_name="Lin",
        email="learner@enroll.org",
        employee_code="EMP-501",
    )
    course = TrainingCourse.objects.create(
        organization=org, title="Cloud Security 101", code="CRS-SEC-101"
    )

    client = APIClient()
    client.force_authenticate(user=emp_user)

    resp = client.post(
        "/api/v1/training/enrollments/",
        {"course": str(course.id)},
        format="json",
    )
    assert resp.status_code == 201
    assert str(resp.data["employee"]) == str(emp.id)
    assert resp.data["course_code"] == "CRS-SEC-101"

    # Duplicate enrollment blocked
    dup = client.post(
        "/api/v1/training/enrollments/",
        {"course": str(course.id)},
        format="json",
    )
    assert dup.status_code == 400
