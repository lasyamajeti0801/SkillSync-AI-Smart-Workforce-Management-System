"""Multi-tenant context tracking, abstract model mixin, and DRF viewset guards."""

from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
from typing import Any

from django.db import models
from rest_framework.exceptions import PermissionDenied

from apps.accounts.models import UserRole
from apps.core.models import UUIDTimeStampedModel

_current_org_id: ContextVar[str | None] = ContextVar("skillsync_current_org_id", default=None)


def set_current_organization_id(org_id: Any | None) -> None:
    """Bind the active tenant organization UUID string for the current execution context."""
    _current_org_id.set(str(org_id) if org_id else None)


def get_current_organization_id() -> str | None:
    """Return the active tenant organization UUID string if bound."""
    return _current_org_id.get()


def clear_current_organization_id() -> None:
    """Clear the bound tenant organization identifier."""
    _current_org_id.set(None)


@contextmanager
def tenant_context(org_id: Any | None):
    """Context manager for scoped background tasks or service calls."""
    previous = get_current_organization_id()
    set_current_organization_id(org_id)
    try:
        yield
    finally:
        set_current_organization_id(previous)


class TenantManager(models.Manager):
    """Manager providing explicit tenant-filtered querysets."""

    def for_organization(self, organization_id: Any):
        if not organization_id:
            return self.none()
        return self.get_queryset().filter(organization_id=organization_id)


class TenantScopedModel(UUIDTimeStampedModel):
    """Abstract base class for all tenant-isolated domain entities."""

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        db_index=True,
    )

    objects = TenantManager()

    class Meta:
        abstract = True


class TenantScopedViewSetMixin:
    """Enforce strict tenant isolation on DRF ModelViewSets."""

    def get_tenant_organization(self):
        user = getattr(self.request, "user", None)
        if not user or not user.is_authenticated:
            raise PermissionDenied("Authentication is required.")

        header_org_id = self.request.headers.get("X-Organization-ID")
        if user.role == UserRole.SUPER_ADMIN and header_org_id:
            from apps.organizations.models import Organization

            org = Organization.objects.filter(id=header_org_id, is_active=True).first()
            if not org:
                raise PermissionDenied(
                    "Requested target organization does not exist or is inactive."
                )
            return org

        if header_org_id and str(user.organization_id) != str(header_org_id):
            raise PermissionDenied("Cross-tenant header override is forbidden.")

        if not user.organization_id:
            raise PermissionDenied("User is not assigned to an active organization.")

        if not user.organization.is_active:
            raise PermissionDenied("Organization account is suspended or inactive.")

        return user.organization

    def get_queryset(self):
        org = self.get_tenant_organization()
        set_current_organization_id(org.id)
        qs = super().get_queryset()
        return qs.filter(organization_id=org.id)

    def perform_create(self, serializer):
        org = self.get_tenant_organization()
        serializer.save(organization=org)
