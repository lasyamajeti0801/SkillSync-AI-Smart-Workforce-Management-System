"""API views for assessment configuration and question management."""

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.models import UserRole
from apps.accounts.permissions import require_roles
from apps.organizations.tenant import TenantScopedViewSetMixin

from .models import AssessmentQuestion, SkillAssessment
from .serializers import (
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


class AssessmentQuestionViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """Direct CRUD for assessment questions (restricted to assessment managers)."""

    queryset = AssessmentQuestion.objects.select_related("assessment")
    serializer_class = AssessmentQuestionAdminSerializer
    permission_classes = [require_roles(*ASSESSMENT_MANAGER_ROLES)]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["assessment", "difficulty"]
