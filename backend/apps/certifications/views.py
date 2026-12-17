"""API views for certification uploads, verification workflow, and reports."""

from datetime import timedelta

from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, permissions, serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from apps.accounts.models import UserRole
from apps.employees.models import Employee
from apps.organizations.tenant import TenantScopedViewSetMixin

from .models import Certification, VerificationStatus
from .serializers import CertificationSerializer
from .tasks import process_certification_expiry

CERT_VERIFIER_ROLES = (
    UserRole.SUPER_ADMIN,
    UserRole.ORG_ADMIN,
    UserRole.HR_MANAGER,
    UserRole.TRAINING_COORDINATOR,
)


class CertificationViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """Manage employee certifications, document uploads, and verifier sign-off."""

    queryset = Certification.objects.select_related("employee", "skill", "verified_by")
    serializer_class = CertificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["verification_status", "employee", "skill"]
    search_fields = ["name", "issuing_organization", "credential_id"]
    ordering_fields = ["expiry_date", "created_at"]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role in CERT_VERIFIER_ROLES:
            return qs
        return qs.filter(employee__user=self.request.user)

    def perform_create(self, serializer):
        org = self.get_tenant_organization()
        employee = serializer.validated_data.get("employee")
        if employee is None:
            employee = Employee.objects.filter(organization=org, user=self.request.user).first()
        if not employee or employee.organization_id != org.id:
            raise serializers.ValidationError({"employee": "Valid tenant employee profile required."})
        serializer.save(organization=org, employee=employee)

    @action(detail=True, methods=["post"])
    def verify(self, request, pk=None):
        """Approve or reject a submitted employee certification (HR/Coordinator/Admin only)."""
        if request.user.role not in CERT_VERIFIER_ROLES:
            return Response(
                {"detail": "Only HR, Training Coordinators, or Admins can verify certifications."},
                status=status.HTTP_403_FORBIDDEN,
            )
        cert = self.get_object()
        decision = str(request.data.get("decision", "")).strip().lower()
        if decision not in (VerificationStatus.VERIFIED, VerificationStatus.REJECTED):
            return Response(
                {"detail": "decision must be 'verified' or 'rejected'."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        cert.verification_status = decision
        cert.verified_by = request.user
        cert.verified_at = timezone.now()
        cert.verification_notes = str(request.data.get("notes", "")).strip()
        cert.save(
            update_fields=[
                "verification_status",
                "verified_by",
                "verified_at",
                "verification_notes",
            ]
        )
        return Response(CertificationSerializer(cert).data, status=status.HTTP_200_OK)

    @action(detail=False, methods=["get"])
    def report(self, request):
        """Summarize organization certification counts by verification status."""
        qs = self.get_queryset()
        today = timezone.now().date()
        return Response(
            {
                "total": qs.count(),
                "verified": qs.filter(verification_status=VerificationStatus.VERIFIED).count(),
                "pending": qs.filter(verification_status=VerificationStatus.PENDING).count(),
                "rejected": qs.filter(verification_status=VerificationStatus.REJECTED).count(),
                "expired": qs.filter(expiry_date__lt=today).count(),
            }
        )

    @action(detail=False, methods=["get"])
    def expiring(self, request):
        """List credentials expiring within the next N days (default 30)."""
        days = max(1, min(365, int(request.query_params.get("days", 30))))
        today = timezone.now().date()
        horizon = today + timedelta(days=days)
        qs = (
            self.get_queryset()
            .filter(expiry_date__gte=today, expiry_date__lte=horizon)
            .order_by("expiry_date")
        )
        return Response(
            {
                "days_ahead": days,
                "count": qs.count(),
                "results": CertificationSerializer(qs, many=True).data,
            }
        )

    @action(detail=False, methods=["post"], url_path="send-reminders")
    def send_reminders(self, request):
        """Trigger certification renewal reminders synchronously for the active organization."""
        if request.user.role not in CERT_VERIFIER_ROLES:
            return Response(
                {"detail": "Only HR, Training Coordinators, or Admins can dispatch reminders."},
                status=status.HTTP_403_FORBIDDEN,
            )
        days = max(1, min(365, int(request.data.get("days_ahead", 30))))
        org = self.get_tenant_organization()
        summary = process_certification_expiry(days_ahead=days, organization_id=str(org.id))
        return Response(summary, status=status.HTTP_200_OK)
