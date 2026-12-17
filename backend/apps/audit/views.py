"""Read-only API views for inspecting organization and platform audit logs."""

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, viewsets

from apps.accounts.models import UserRole
from apps.accounts.permissions import require_roles

from .models import AuditLog
from .serializers import AuditLogSerializer


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """Query login history, mutations, admin actions, and security events."""

    queryset = AuditLog.objects.select_related("organization", "actor")
    serializer_class = AuditLogSerializer
    permission_classes = [
        require_roles(UserRole.SUPER_ADMIN, UserRole.ORG_ADMIN, UserRole.HR_MANAGER)
    ]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["event_type", "http_method", "status_code"]
    search_fields = ["actor_email", "action", "resource_path"]
    ordering_fields = ["created_at", "status_code"]

    def get_queryset(self):
        user = self.request.user
        if user.role == UserRole.SUPER_ADMIN:
            return self.queryset
        return self.queryset.filter(organization=user.organization)
