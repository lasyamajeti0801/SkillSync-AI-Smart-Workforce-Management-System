"""REST API views for notifications center and user notification preferences."""

from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import UserRole
from apps.accounts.permissions import require_roles
from apps.organizations.tenant import TenantScopedViewSetMixin

from .models import Notification, NotificationPreference
from .serializers import NotificationPreferenceSerializer, NotificationSerializer
from .tasks import send_incomplete_training_reminders


class NotificationViewSet(TenantScopedViewSetMixin, viewsets.ReadOnlyModelViewSet):
    """List notifications and mark individual or all items as read."""

    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return super().get_queryset().filter(recipient=self.request.user)

    @action(detail=True, methods=["post"], url_path="mark-read")
    def mark_read(self, request, pk=None):
        notif = self.get_object()
        notif.is_read = True
        notif.read_at = notif.read_at or timezone.now()
        notif.save(update_fields=["is_read", "read_at"])
        return Response(NotificationSerializer(notif).data)

    @action(detail=False, methods=["post"], url_path="mark-all-read")
    def mark_all_read(self, request):
        updated = self.get_queryset().filter(is_read=False).update(
            is_read=True, read_at=timezone.now()
        )
        return Response({"marked_read": updated}, status=status.HTTP_200_OK)


class NotificationPreferenceView(APIView):
    """Get or update the authenticated user's notification channel preferences."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        pref, _ = NotificationPreference.objects.get_or_create(
            user=request.user,
            defaults={"organization": request.user.organization},
        )
        return Response(NotificationPreferenceSerializer(pref).data)

    def put(self, request):
        pref, _ = NotificationPreference.objects.get_or_create(
            user=request.user,
            defaults={"organization": request.user.organization},
        )
        serializer = NotificationPreferenceSerializer(pref, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class TrainingReminderDispatchView(APIView):
    """Trigger preference-aware training reminder notifications & emails for tenant learners."""

    permission_classes = [
        require_roles(
            UserRole.SUPER_ADMIN,
            UserRole.ORG_ADMIN,
            UserRole.HR_MANAGER,
            UserRole.TRAINING_COORDINATOR,
        )
    ]

    def post(self, request):
        org = request.user.organization
        if not org:
            return Response({"reminders_dispatched": 0})
        count = send_incomplete_training_reminders(organization_id=str(org.id))
        return Response({"reminders_dispatched": count}, status=status.HTTP_200_OK)
