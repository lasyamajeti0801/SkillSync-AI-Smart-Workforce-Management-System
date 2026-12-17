"""Tests for email notification service, Celery training reminders, and project assignment emails."""

import pytest
from apps.accounts.models import User, UserRole
from apps.employees.models import Employee
from apps.notifications.models import Notification, NotificationPreference
from apps.organizations.models import Organization
from apps.projects.models import Project, ProjectAssignment
from apps.training.models import EnrollmentStatus, TrainingCourse, TrainingEnrollment
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_email_notifications_honor_preferences_for_training_and_project_alerts(mailoutbox):
    org = Organization.objects.create(name="MailOrg", slug="mailorg")
    pm = User.objects.create_user(
        email="pm@mail.org",
        password="Password123!",
        first_name="Pat",
        last_name="PM",
        role=UserRole.PROJECT_MANAGER,
        organization=org,
    )
    hr = User.objects.create_user(
        email="hr@mail.org",
        password="Password123!",
        first_name="Hana",
        last_name="HR",
        role=UserRole.HR_MANAGER,
        organization=org,
    )
    emp_user = User.objects.create_user(
        email="dev@mail.org",
        password="Password123!",
        first_name="Alex",
        last_name="Dev",
        role=UserRole.EMPLOYEE,
        organization=org,
    )
    emp = Employee.objects.create(
        organization=org,
        user=emp_user,
        first_name="Alex",
        last_name="Dev",
        email="dev@mail.org",
        employee_code="EMP-M1",
    )

    course = TrainingCourse.objects.create(
        organization=org, title="Clean Architecture", code="CRS-CA1"
    )
    TrainingEnrollment.objects.create(
        organization=org,
        course=course,
        employee=emp,
        status=EnrollmentStatus.IN_PROGRESS,
        progress_percentage=40,
    )

    client = APIClient()
    client.force_authenticate(user=hr)
    r_train = client.post("/api/v1/notifications/dispatch-training-reminders/")
    assert r_train.status_code == 200
    assert r_train.data["reminders_dispatched"] == 1
    assert len(mailoutbox) == 1
    assert "Clean Architecture" in mailoutbox[0].subject

    # Opt out of email notifications; project approval should skip email but still send in-app
    pref = NotificationPreference.objects.get(user=emp_user)
    pref.email_enabled = False
    pref.save(update_fields=["email_enabled"])

    proj = Project.objects.create(organization=org, name="Nova", code="PRJ-NOV", project_manager=pm)
    assign = ProjectAssignment.objects.create(
        organization=org, project=proj, employee=emp, allocation_percentage=50
    )

    client.force_authenticate(user=pm)
    dec = client.post(
        f"/api/v1/projects/allocations/{assign.id}/decide/",
        {"decision": "approve"},
        format="json",
    )
    assert dec.status_code == 200
    assert len(mailoutbox) == 1
    assert Notification.objects.filter(recipient=emp_user).count() == 2
