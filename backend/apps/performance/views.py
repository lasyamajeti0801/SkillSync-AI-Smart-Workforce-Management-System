"""API views for performance KPIs, goals, and self/manager assessment workflows."""

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, permissions, serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.models import UserRole
from apps.accounts.permissions import require_roles
from apps.employees.models import Employee
from apps.organizations.tenant import TenantScopedViewSetMixin

from .models import (
    GoalStatus,
    PerformanceGoal,
    PerformanceIndicator,
    PerformanceReview,
    ReviewStatus,
)
from .serializers import (
    PerformanceGoalSerializer,
    PerformanceIndicatorSerializer,
    PerformanceReviewSerializer,
)

PERF_MANAGER_ROLES = (
    UserRole.SUPER_ADMIN,
    UserRole.ORG_ADMIN,
    UserRole.HR_MANAGER,
    UserRole.PROJECT_MANAGER,
)


class PerformanceIndicatorViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """CRUD for organization performance indicators."""

    queryset = PerformanceIndicator.objects.all()
    serializer_class = PerformanceIndicatorSerializer
    permission_classes = [require_roles(*PERF_MANAGER_ROLES, read_only_authenticated=True)]


class PerformanceGoalViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """Manage employee performance goals with progress auto-completion."""

    queryset = PerformanceGoal.objects.select_related("employee", "indicator")
    serializer_class = PerformanceGoalSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ["employee", "status"]
    search_fields = ["title", "description"]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role in PERF_MANAGER_ROLES:
            return qs
        return qs.filter(employee__user=self.request.user)

    def perform_create(self, serializer):
        org = self.get_tenant_organization()
        employee = serializer.validated_data.get("employee")
        if employee is None:
            employee = Employee.objects.filter(organization=org, user=self.request.user).first()
        if not employee or employee.organization_id != org.id:
            raise serializers.ValidationError({"employee": "Valid tenant employee profile required."})
        goal = serializer.save(organization=org, employee=employee)
        self._sync_status(goal)

    def perform_update(self, serializer):
        goal = serializer.save()
        self._sync_status(goal)

    def _sync_status(self, goal: PerformanceGoal) -> None:
        if goal.target_value > 0:
            pct = max(0, min(100, round((goal.current_value / goal.target_value) * 100)))
            goal.progress_percentage = pct
        if goal.progress_percentage >= 100:
            goal.status = GoalStatus.ACHIEVED
        elif goal.progress_percentage > 0 and goal.status == GoalStatus.NOT_STARTED:
            goal.status = GoalStatus.IN_PROGRESS
        goal.save(update_fields=["progress_percentage", "status"])


class PerformanceReviewViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """Manage employee self-assessments and manager performance reviews."""

    queryset = PerformanceReview.objects.select_related("employee", "reviewer")
    serializer_class = PerformanceReviewSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["employee", "review_period", "status"]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role in PERF_MANAGER_ROLES:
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

    @action(detail=True, methods=["post"], url_path="submit-self")
    def submit_self(self, request, pk=None):
        """Employee submits self-assessment notes and rating (1-5)."""
        review = self.get_object()
        if review.employee.user_id != request.user.id and request.user.role not in PERF_MANAGER_ROLES:
            return Response(
                {"detail": "Only the employee can submit their self-assessment."},
                status=status.HTTP_403_FORBIDDEN,
            )
        review.self_assessment_notes = str(request.data.get("self_assessment_notes", "")).strip()
        if "self_rating" in request.data and request.data["self_rating"] is not None:
            review.self_rating = max(1, min(5, int(request.data["self_rating"])))
        review.status = ReviewStatus.SELF_SUBMITTED
        review.save(update_fields=["self_assessment_notes", "self_rating", "status"])
        return Response(PerformanceReviewSerializer(review).data)

    @action(detail=True, methods=["post"], url_path="submit-manager")
    def submit_manager(self, request, pk=None):
        """Manager or HR finalizes human review feedback and score."""
        if request.user.role not in PERF_MANAGER_ROLES:
            return Response(
                {"detail": "Manager or HR permissions required."}, status=status.HTTP_403_FORBIDDEN
            )
        review = self.get_object()
        review.manager_feedback = str(request.data.get("manager_feedback", "")).strip()
        rating = max(1, min(5, int(request.data.get("manager_rating", 3))))
        review.manager_rating = rating
        review.reviewer = request.user
        # Transparent average of human ratings scaled to 0-100
        if review.self_rating:
            review.overall_score = round(((rating * 0.7 + review.self_rating * 0.3) / 5.0) * 100.0, 2)
        else:
            review.overall_score = round((rating / 5.0) * 100.0, 2)
        review.status = ReviewStatus.FINALIZED
        review.save(
            update_fields=[
                "manager_feedback",
                "manager_rating",
                "reviewer",
                "overall_score",
                "status",
            ]
        )
        return Response(PerformanceReviewSerializer(review).data)
