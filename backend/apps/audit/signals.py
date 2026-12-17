"""Django auth signals recording login successes and failed authentication attempts."""

from django.contrib.auth.signals import user_logged_in, user_login_failed
from django.dispatch import receiver

from .models import AuditEventType, AuditLog


def _extract_ip(request) -> str | None:
    if request is None:
        return None
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    if xff:
        return xff.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


@receiver(user_logged_in)
def log_user_login(sender, request, user, **kwargs):
    AuditLog.objects.create(
        organization=getattr(user, "organization", None),
        actor=user,
        actor_email=getattr(user, "email", "") or "",
        event_type=AuditEventType.LOGIN_SUCCESS,
        action="user.login",
        resource_path=getattr(request, "path", "/api/v1/auth/login/"),
        http_method="POST",
        status_code=200,
        ip_address=_extract_ip(request),
    )


@receiver(user_login_failed)
def log_user_login_failed(sender, credentials, request, **kwargs):
    email = ""
    if isinstance(credentials, dict):
        email = str(credentials.get("email") or credentials.get("username") or "")[:254]
    AuditLog.objects.create(
        actor_email=email,
        event_type=AuditEventType.SECURITY_EVENT,
        action="user.login_failed",
        resource_path=getattr(request, "path", "/api/v1/auth/login/"),
        http_method="POST",
        status_code=401,
        ip_address=_extract_ip(request),
    )
