"""API views for assessment configuration and question management."""

from datetime import timedelta

from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.models import UserRole
from apps.accounts.permissions import require_roles
from apps.employees.models import Employee
from apps.organizations.tenant import TenantScopedViewSetMixin

from .models import AssessmentAttempt, AssessmentQuestion, AttemptStatus, SkillAssessment
from .scoring import grade_assessment_attempt
from .serializers import (
    AssessmentAttemptSerializer,
    AssessmentQuestionAdminSerializer,
    AssessmentQuestionPublicSerializer,
    SkillAssessmentSerializer,
)

ASSESSMENT_MANAGER_ROLES = (
    UserRole.ORG_ADMIN,
    UserRole.HR_MANAGER,
    UserRole.TRAINING_COORDINATOR,
)


class SkillAssessmentViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """CRUD and question management for technical skill assessments."""

    queryset = SkillAssessment.objects.select_related("skill").prefetch_related("questions")
    serializer_class = SkillAssessmentSerializer
    permission_classes = [require_roles(*ASSESSMENT_MANAGER_ROLES, read_only_authenticated=True)]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ["skill", "is_active"]
    search_fields = ["title", "description"]

    def perform_create(self, serializer):
        org = self.get_tenant_organization()
        serializer.save(organization=org, created_by=self.request.user)

    @action(detail=True, methods=["get", "post"])
    def questions(self, request, pk=None):
        """List assessment questions (hiding answer key for non-managers) or add a question."""
        assessment = self.get_object()
        if request.method == "GET":
            is_manager = request.user.role in (*ASSESSMENT_MANAGER_ROLES, UserRole.SUPER_ADMIN)
            ser_cls = (
                AssessmentQuestionAdminSerializer
                if is_manager
                else AssessmentQuestionPublicSerializer
            )
            return Response(ser_cls(assessment.questions.all(), many=True).data)

        if request.user.role not in (*ASSESSMENT_MANAGER_ROLES, UserRole.SUPER_ADMIN):
            return Response(
                {"detail": "Only administrators, HR, or training coordinators can add questions."},
                status=status.HTTP_403_FORBIDDEN,
            )

        payload = dict(request.data)
        payload["assessment"] = str(assessment.id)
        serializer = AssessmentQuestionAdminSerializer(data=payload)
        serializer.is_valid(raise_exception=True)
        question = serializer.save(organization=assessment.organization)
        return Response(
            AssessmentQuestionAdminSerializer(question).data, status=status.HTTP_201_CREATED
        )

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def start(self, request, pk=None):
        """Start a timed assessment attempt for the authenticated employee."""
        assessment = self.get_object()
        employee = Employee.objects.filter(
            organization=assessment.organization, user=request.user
        ).first()
        if not employee:
            employee = Employee.objects.filter(
                organization=assessment.organization, email=request.user.email
            ).first()
        if not employee:
            return Response(
                {"detail": "No employee profile linked to this account."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        now = timezone.now()
        attempt = AssessmentAttempt.objects.create(
            organization=assessment.organization,
            assessment=assessment,
            employee=employee,
            started_at=now,
            expires_at=now + timedelta(minutes=assessment.duration_minutes),
        )
        questions = AssessmentQuestionPublicSerializer(assessment.questions.all(), many=True).data
        return Response(
            {"attempt": AssessmentAttemptSerializer(attempt).data, "questions": questions},
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def submit(self, request, pk=None):
        """Grade and finalize a timed assessment attempt."""
        assessment = self.get_object()
        attempt_id = request.data.get("attempt_id")
        attempt = AssessmentAttempt.objects.filter(
            id=attempt_id,
            organization=assessment.organization,
            assessment=assessment,
        ).first()
        if not attempt:
            return Response({"detail": "Attempt not found."}, status=status.HTTP_404_NOT_FOUND)
        if attempt.status != AttemptStatus.IN_PROGRESS:
            return Response(
                {"detail": "Assessment attempt has already been finalized."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        answers = request.data.get("answers", {})
        graded = grade_assessment_attempt(attempt, answers)
        return Response(AssessmentAttemptSerializer(graded).data, status=status.HTTP_200_OK)


class AssessmentAttemptHistoryView(generics.ListAPIView):
    """List assessment attempt history scoped to tenant and user role."""

    serializer_class = AssessmentAttemptSerializer

    def get_queryset(self):
        user = self.request.user
        if not user.organization_id:
            return AssessmentAttempt.objects.none()
        qs = AssessmentAttempt.objects.filter(organization_id=user.organization_id).select_related(
            "assessment", "assessment__skill", "employee"
        )
        if user.role == UserRole.EMPLOYEE:
            return qs.filter(employee__email=user.email)
        return qs


class AssessmentQuestionViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """Direct CRUD for assessment questions (restricted to assessment managers)."""

    queryset = AssessmentQuestion.objects.select_related("assessment")
    serializer_class = AssessmentQuestionAdminSerializer
    permission_classes = [require_roles(*ASSESSMENT_MANAGER_ROLES)]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["assessment", "difficulty"]
