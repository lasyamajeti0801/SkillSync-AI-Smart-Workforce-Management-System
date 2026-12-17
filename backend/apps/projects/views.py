"""API views for project lifecycle, milestones, and tasks."""

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, viewsets

from apps.accounts.models import UserRole
from apps.accounts.permissions import require_roles
from apps.organizations.tenant import TenantScopedViewSetMixin

from .models import Project, ProjectMilestone, ProjectTask, TaskStatus
from .serializers import ProjectMilestoneSerializer, ProjectSerializer, ProjectTaskSerializer

PROJECT_MANAGER_ROLES = (
    UserRole.ORG_ADMIN,
    UserRole.HR_MANAGER,
    UserRole.PROJECT_MANAGER,
)


def _recalculate_project_progress(project: Project) -> None:
    total = project.tasks.count()
    if total == 0:
        return
    done = project.tasks.filter(status=TaskStatus.DONE).count()
    project.progress_percentage = round((done / total) * 100)
    project.save(update_fields=["progress_percentage"])


class ProjectViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """CRUD and filtering for multi-tenant projects."""

    queryset = Project.objects.select_related("department", "project_manager").prefetch_related(
        "milestones", "tasks", "skill_requirements__skill", "assignments__employee"
    )
    serializer_class = ProjectSerializer
    permission_classes = [require_roles(*PROJECT_MANAGER_ROLES, read_only_authenticated=True)]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["status", "priority", "department"]
    search_fields = ["name", "code", "description"]
    ordering_fields = ["deadline", "priority", "progress_percentage", "created_at"]

    def perform_create(self, serializer):
        org = self.get_tenant_organization()
        serializer.save(
            organization=org,
            project_manager=serializer.validated_data.get("project_manager") or self.request.user,
        )


class ProjectMilestoneViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """CRUD for project delivery milestones."""

    queryset = ProjectMilestone.objects.select_related("project")
    serializer_class = ProjectMilestoneSerializer
    permission_classes = [require_roles(*PROJECT_MANAGER_ROLES, read_only_authenticated=True)]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["project", "is_completed"]


class ProjectTaskViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """CRUD for project tasks with automatic project progress recalculation."""

    queryset = ProjectTask.objects.select_related("project", "milestone", "assignee")
    serializer_class = ProjectTaskSerializer
    permission_classes = [require_roles(*PROJECT_MANAGER_ROLES, read_only_authenticated=True)]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["project", "milestone", "status", "assignee"]

    def perform_create(self, serializer):
        org = self.get_tenant_organization()
        task = serializer.save(organization=org)
        _recalculate_project_progress(task.project)

    def perform_update(self, serializer):
        task = serializer.save()
        _recalculate_project_progress(task.project)
