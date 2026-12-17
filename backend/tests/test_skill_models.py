"""Tests for SkillCategory, Skill normalization, and EmployeeSkill proficiency models."""

import pytest
from apps.employees.models import Employee
from apps.organizations.models import Organization
from apps.skills.models import EmployeeSkill, Skill, SkillCategory, SkillType
from django.db import IntegrityError, transaction


@pytest.mark.django_db
def test_skill_taxonomy_normalization_and_employee_mapping():
    org = Organization.objects.create(name="Skills Corp", contact_email="hr@skills.io")
    cat = SkillCategory.objects.create(organization=org, name="Cloud & DevOps")
    skill = Skill.objects.create(
        organization=org,
        category=cat,
        name="  Kubernetes  ",
        skill_type=SkillType.TECHNICAL,
        aliases=["k8s", "kube"],
    )
    assert cat.slug == "cloud-devops"
    assert skill.normalized_name == "kubernetes"

    emp = Employee.objects.create(
        organization=org,
        first_name="Mira",
        last_name="Das",
        email="mira@skills.io",
        job_title="SRE Lead",
    )
    mapping = EmployeeSkill.objects.create(
        organization=org, employee=emp, skill=skill, proficiency_level=4, years_used=3.5
    )
    assert mapping.proficiency_level == 4

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Skill.objects.create(organization=org, category=cat, name="kubernetes")

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            EmployeeSkill.objects.create(
                organization=org, employee=emp, skill=skill, proficiency_level=5
            )
