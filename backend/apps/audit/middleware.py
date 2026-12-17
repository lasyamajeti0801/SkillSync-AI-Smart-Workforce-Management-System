"""Middleware capturing API mutations, admin actions, and 401/403 security denials."""

from .models import AuditEventType, AuditLog
from .signals import _extract_ip


class AuditLogMiddleware:
    """Records authenticated API write operations and unauthorized access responses."""

    MUTATING_METHODS = {"POST", "PUT", "PATCH", "DELETE"}
    ADMIN_PATH_PREFIXES = (
        "/api/v1/organizations/",
        "/api/v1/audit/",
        "/api/v1/auth/",
    )

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        path = getattr(request, "path", "")
        if not path.startswith("/api/"):
            return response

        method = getattr(request, "method", "GET")
        status_code = getattr(response, "status_code", 200)
        user = getattr(request, "user", None)
        is_auth = bool(user and getattr(user, "is_authenticated", False))

        should_log = (
            (is_auth and method in self.MUTATING_METHODS)
            or status_code in (401, 403, 429)
        )
        if not should_log:
            return response

        if status_code in (401, 403, 429):
            event_type = AuditEventType.SECURITY_EVENT
        elif any(path.startswith(prefix) for prefix in self.ADMIN_PATH_PREFIXES):
            event_type = AuditEventType.ADMIN_ACTION
        else:
            event_type = AuditEventType.DATA_MUTATION

        AuditLog.objects.create(
            organization=getattr(user, "organization", None) if is_auth else None,
            actor=user if is_auth else None,
            actor_email=getattr(user, "email", "") if is_auth else "",
            event_type=event_type,
            action=f"{method.lower()}:{path}",
            resource_path=path[:255],
            http_method=method[:12],
            status_code=status_code,
            ip_address=_extract_ip(request),
        )
        return response
