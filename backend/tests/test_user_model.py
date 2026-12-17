"""Tests for custom User, Role, and Permission models."""

import pytest
from apps.accounts.models import Permission, RolePermission, UserRole
from django.contrib.auth import get_user_model
from django.db import IntegrityError

User = get_user_model()


@pytest.mark.django_db
def test_create_user_and_superuser():
    user = User.objects.create_user(
        email="Employee@SkillSync.AI",
        password="StrongPassword123!",
        first_name="Asha",
        last_name="Rao",
        role=UserRole.HR_MANAGER,
    )
    assert user.email == "employee@skillsync.ai"
    assert user.check_password("StrongPassword123!")
    assert user.role == UserRole.HR_MANAGER
    assert user.full_name == "Asha Rao"

    admin = User.objects.create_superuser(
        email="root@skillsync.ai",
        password="RootPassword123!",
        first_name="Root",
        last_name="Admin",
    )
    assert admin.is_superuser is True
    assert admin.is_staff is True
    assert admin.role == UserRole.SUPER_ADMIN


@pytest.mark.django_db
def test_role_permission_uniqueness():
    perm = Permission.objects.create(
        code="employees.view",
        module="employees",
        description="View employee records",
    )
    RolePermission.objects.create(role=UserRole.HR_MANAGER, permission=perm)
    with pytest.raises(IntegrityError):
        RolePermission.objects.create(role=UserRole.HR_MANAGER, permission=perm)
