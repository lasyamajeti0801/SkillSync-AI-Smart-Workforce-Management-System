"""Integration tests for project lifecycle, tenant isolation, matching, optimization, and approvals."""

import pytest
from apps.accounts.models import User, UserRole
from apps.employees.models import Employee
from apps.organizations.models import Organization
from apps.projects.models import Project, ProjectSkillRequirement, TaskStatus
from apps.skills.models import EmployeeSkill, Skill
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_cross_tenant_and_rbac_guards_on_project_matching_and_allocation():
    org_a = Organization.objects.create(name="TenantA", slug="tenanta")
    org_b = Organization.objects.create(name="TenantB", slug="tenantb")

    pm_a = User.objects.create_user(
        email="pm@tenanta.org",
        password="Password123!",
        first_name="PM",
        last_name="A",
        role=UserRole.PROJECT_MANAGER,
        organization=org_a,
    )
    pm_b = User.objects.create_user(
        email="pm@tenantb.org",
        password="Password123!",
        first_name="PM",
        last_name="B",
        role=UserRole.PROJECT_MANAGER,
        organization=org_b,
    )
    emp_user = User.objects.create_user(
        email="dev@tenanta.org",
        password="Password123!",
        first_name="Dev",
        last_name="One",
        role=UserRole.EMPLOYEE,
        organization=org_a,
    )
    emp_a = Employee.objects.create(
        organization=org_a,
        user=emp_user,
        first_name="Dev",
        last_name="One",
        email="dev@tenanta.org",
        employee_code="EMP-A1",
        availability_percentage=100,
    )
    py = Skill.objects.create(organization=org_a, name="Python", normalized_name="python")
    EmployeeSkill.objects.create(organization=org_a, employee=emp_a, skill=py, proficiency_level=5)

    proj_a = Project.objects.create(
        organization=org_a, name="Core Platform", code="PRJ-A1", project_manager=pm_a
    )
    ProjectSkillRequirement.objects.create(
        organization=org_a, project=proj_a, skill=py, minimum_proficiency=4, required_headcount=1
    )

    client = APIClient()

    # Cross-tenant manager cannot fetch Org A recommendations or propose allocation
    client.force_authenticate(user=pm_b)
    assert client.get(f"/api/v1/projects/{proj_a.id}/recommendations/").status_code == 404
    assert (
        client.post(
            f"/api/v1/projects/{proj_a.id}/propose-allocation/",
            {"employee": str(emp_a.id), "allocation_percentage": 50},
            format="json",
        ).status_code
        == 404
    )

    # Employee role cannot propose allocations (403)
    client.force_authenticate(user=emp_user)
    assert (
        client.post(
            f"/api/v1/projects/{proj_a.id}/propose-allocation/",
            {"employee": str(emp_a.id), "allocation_percentage": 50},
            format="json",
        ).status_code
        == 403
    )

    # Org A PM creates tasks -> progress updates -> propose & approve -> availability endpoint reflects 50%
    client.force_authenticate(user=pm_a)
    t1 = client.post(
        "/api/v1/projects/tasks/",
        {"project": str(proj_a.id), "title": "Setup API", "status": TaskStatus.DONE},
        format="json",
    )
    t2 = client.post(
        "/api/v1/projects/tasks/",
        {"project": str(proj_a.id), "title": "Write Docs", "status": TaskStatus.TODO},
        format="json",
    )
    assert t1.status_code == 201 and t2.status_code == 201
    proj_a.refresh_from_db()
    assert proj_a.progress_percentage == 50

    prop = client.post(
        f"/api/v1/projects/{proj_a.id}/propose-allocation/",
        {"employee": str(emp_a.id), "allocation_percentage": 50},
        format="json",
    )
    assert prop.status_code == 201
    dec = client.post(
        f"/api/v1/projects/allocations/{prop.data['id']}/decide/",
        {"decision": "approve"},
        format="json",
    )
    assert dec.status_code == 200

    avail_resp = client.get("/api/v1/employees/availability/")
    assert avail_resp.status_code == 200
    row = next(r for r in avail_resp.data["employees"] if r["employee_id"] == str(emp_a.id))
    assert row["allocated_percentage"] == 50
    assert row["available_percentage"] == 50
