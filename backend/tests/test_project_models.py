"""Tests for Project, Requirement, Milestone, Task, and Assignment models."""

from datetime import date

import pytest
from apps.employees.models import Employee
from apps.organizations.models import Organization
from apps.projects.models import (
    AssignmentStatus,
    Project,
    ProjectAssignment,
    ProjectMilestone,
    ProjectSkillRequirement,
    ProjectStatus,
    ProjectTask,
)
from apps.skills.models import Skill


@pytest.mark.django_db
def test_project_and_resource_allocation_models():
    org = Organization.objects.create(name="Proj Org", contact_email="pm@proj.io")
    skill = Skill.objects.create(organization=org, name="Python")
    emp = Employee.objects.create(
        organization=org, first_name="Leo", last_name="Park", email="leo@proj.io", job_title="SWE"
    )
    proj = Project.objects.create(
        organization=org,
        name="AI Search Platform",
        code="PRJ-01",
        status=ProjectStatus.ACTIVE,
        deadline=date(2027, 3, 1),
    )
    req = ProjectSkillRequirement.objects.create(
        organization=org, project=proj, skill=skill, minimum_proficiency=4, required_headcount=2
    )
    ms = ProjectMilestone.objects.create(
        organization=org, project=proj, title="Beta Release", due_date=date(2027, 2, 1)
    )
    task = ProjectTask.objects.create(
        organization=org, project=proj, milestone=ms, title="Index Pipeline", assignee=emp
    )
    assign = ProjectAssignment.objects.create(
        organization=org,
        project=proj,
        employee=emp,
        allocation_percentage=60,
        status=AssignmentStatus.PROPOSED,
        match_score=0.91,
    )
    assert req.minimum_proficiency == 4
    assert task.milestone == ms
    assert assign.status == AssignmentStatus.PROPOSED
