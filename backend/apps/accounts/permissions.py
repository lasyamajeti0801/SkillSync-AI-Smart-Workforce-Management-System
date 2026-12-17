"""Role-Based Access Control (RBAC) capability matrix and DRF permission classes."""

from __future__ import annotations

from rest_framework import permissions

from .models import RolePermission, UserRole

ROLE_CAPABILITIES: dict[str, set[str]] = {
    UserRole.SUPER_ADMIN: {
        "platform.manage",
        "organizations.manage",
        "users.manage",
        "employees.manage",
        "skills.manage",
        "assessments.manage",
        "projects.manage",
        "allocations.approve",
        "training.manage",
        "certifications.verify",
        "analytics.view",
        "audit.view",
        "system.admin",
    },
    UserRole.ORG_ADMIN: {
        "organizations.manage",
        "branches.manage",
        "users.manage",
        "employees.manage",
        "departments.manage",
        "skills.manage",
        "assessments.manage",
        "projects.manage",
        "allocations.approve",
        "training.manage",
        "certifications.verify",
        "analytics.view",
        "audit.view",
    },
    UserRole.HR_MANAGER: {
        "employees.manage",
        "departments.manage",
        "skills.manage",
        "assessments.view",
        "training.recommend",
        "certifications.verify",
        "performance.manage",
        "careers.manage",
        "analytics.view",
    },
    UserRole.PROJECT_MANAGER: {
        "employees.view",
        "skills.view",
        "projects.manage",
        "matching.run",
        "allocations.approve",
        "performance.feedback",
        "analytics.view",
    },
    UserRole.TRAINING_COORDINATOR: {
        "employees.view",
        "skills.view",
        "training.manage",
        "certifications.verify",
        "analytics.view",
    },
    UserRole.EMPLOYEE: {
        "profile.self",
        "resume.upload",
        "assessments.take",
        "training.enroll",
        "certifications.upload",
        "careers.apply",
        "feedback.submit",
    },
}


def get_effective_capabilities(user) -> list[str]:
    """Return sorted capability codes combining baseline role capabilities and DB grants."""
    if not user or not user.is_authenticated:
        return []
    caps = set(ROLE_CAPABILITIES.get(user.role, set()))
    db_codes = RolePermission.objects.filter(role=user.role).values_list(
        "permission__code", flat=True
    )
    caps.update(db_codes)
    return sorted(caps)


def user_has_capability(user, code: str) -> bool:
    """Check whether an authenticated user holds a capability code."""
    if not user or not user.is_authenticated:
        return False
    if user.role == UserRole.SUPER_ADMIN:
        return True
    return code in get_effective_capabilities(user)


class RoleRequiredPermission(permissions.BasePermission):
    """Base DRF permission class enforcing allowed UserRole memberships."""

    allowed_roles: tuple[str, ...] = ()
    allow_read_only_for_authenticated: bool = False

    def has_permission(self, request, view) -> bool:
        user = getattr(request, "user", None)
        if not user or not user.is_authenticated or not user.is_active:
            return False
        if self.allow_read_only_for_authenticated and request.method in permissions.SAFE_METHODS:
            return True
        if user.role == UserRole.SUPER_ADMIN:
            return True
        return user.role in self.allowed_roles


def require_roles(*roles: str, read_only_authenticated: bool = False):
    """Factory returning a DRF permission class configured for specific roles."""

    class _ConfiguredRolePermission(RoleRequiredPermission):
        allowed_roles = tuple(roles)
        allow_read_only_for_authenticated = read_only_authenticated

    _ConfiguredRolePermission.__name__ = f"RequireRoles_{'_'.join(roles)}"
    return _ConfiguredRolePermission


class IsSuperAdmin(RoleRequiredPermission):
    allowed_roles = (UserRole.SUPER_ADMIN,)


class IsOrgAdmin(RoleRequiredPermission):
    allowed_roles = (UserRole.ORG_ADMIN,)


class IsHRManager(RoleRequiredPermission):
    allowed_roles = (UserRole.ORG_ADMIN, UserRole.HR_MANAGER)


class IsProjectManager(RoleRequiredPermission):
    allowed_roles = (UserRole.ORG_ADMIN, UserRole.PROJECT_MANAGER)


class IsTrainingCoordinator(RoleRequiredPermission):
    allowed_roles = (UserRole.ORG_ADMIN, UserRole.TRAINING_COORDINATOR)


class HasModuleCapability(permissions.BasePermission):
    """Checks `view.required_capability` against the user's effective RBAC capabilities."""

    def has_permission(self, request, view) -> bool:
        code = getattr(view, "required_capability", None)
        if not code:
            return bool(request.user and request.user.is_authenticated)
        return user_has_capability(request.user, code)
