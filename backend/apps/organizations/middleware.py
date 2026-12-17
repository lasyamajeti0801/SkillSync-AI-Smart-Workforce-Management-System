"""Tenant isolation middleware for HTTP requests."""

from __future__ import annotations

from django.http import JsonResponse

from apps.accounts.models import UserRole

from .tenant import clear_current_organization_id, set_current_organization_id


class TenantIsolationMiddleware:
    """Populate and clean up tenant context while blocking cross-tenant header spoofing."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        clear_current_organization_id()
        request.tenant = None

        user = getattr(request, "user", None)
        header_org_id = request.headers.get("X-Organization-ID")

        if user and user.is_authenticated:
            if header_org_id and user.role != UserRole.SUPER_ADMIN:
                if str(user.organization_id) != str(header_org_id):
                    return JsonResponse(
                        {
                            "detail": "Cross-tenant access via X-Organization-ID header is forbidden."
                        },
                        status=403,
                    )
            if user.organization_id:
                request.tenant = user.organization
                set_current_organization_id(user.organization_id)

        try:
            response = self.get_response(request)
        finally:
            clear_current_organization_id()

        return response
