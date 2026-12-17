"""Tests for internal job applications, skill-based match scoring, and review workflow."""

import pytest
from apps.accounts.models import User, UserRole
from apps.careers.models import ApplicationStatus, InternalJobPosting
from apps.employees.models import Employee
from apps.organizations.models import Organization
from apps.skills.models import EmployeeSkill, Skill
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_employee_internal_job_application_and_status_tracking():
    org = Organization.objects.create(name="AppOrg", slug="apporg")
    hr = User.objects.create_user(
        email="hr@app.org",
        password="Password123!",
        first_name="HR",
        last_name="Lead",
        role=UserRole.HR_MANAGER,
        organization=org,
    )
    emp_user = User.objects.create_user(
        email="dev@app.org",
        password="Password123!",
        first_name="Nina",
        last_name="Dev",
        role=UserRole.EMPLOYEE,
        organization=org,
    )
    emp = Employee.objects.create(
        organization=org,
        user=emp_user,
        first_name="Nina",
        last_name="Dev",
        email="dev@app.org",
        employee_code="EMP-J1",
        years_of_experience=5,
    )
    py = Skill.objects.create(organization=org, name="Python", normalized_name="python")
    EmployeeSkill.objects.create(organization=org, employee=emp, skill=py, proficiency_level=5)

    job = InternalJobPosting.objects.create(
        organization=org,
        title="Backend Lead",
        code="JOB-BE1",
        required_skills=["Python"],
    )

    client = APIClient()
    client.force_authenticate(user=emp_user)
    apply_resp = client.post(
        f"/api/v1/careers/jobs/{job.id}/apply/",
        {"cover_note": "Leading API architecture"},
        format="json",
    )
    assert apply_resp.status_code == 201
    assert apply_resp.data["match_score"] > 70.0
    app_id = apply_resp.data["id"]

    # Duplicate application prevented
    assert client.post(f"/api/v1/careers/jobs/{job.id}/apply/", {}, format="json").status_code == 400

    # Employee cannot transition status (403)
    assert (
        client.post(
            f"/api/v1/careers/applications/{app_id}/update_status/",
            {"status": ApplicationStatus.SHORTLISTED},
            format="json",
        ).status_code
        == 403
    )

    # HR shortlists application
    client.force_authenticate(user=hr)
    upd = client.post(
        f"/api/v1/careers/applications/{app_id}/update_status/",
        {"status": ApplicationStatus.SHORTLISTED},
        format="json",
    )
    assert upd.status_code == 200
    assert upd.data["status"] == ApplicationStatus.SHORTLISTED
