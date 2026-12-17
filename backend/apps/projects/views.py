"""API views for project lifecycle, milestones, and tasks."""

import csv
import io

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response

from apps.accounts.models import UserRole
from apps.accounts.permissions import require_roles
from apps.organizations.tenant import TenantScopedViewSetMixin
from apps.skills.models import Skill

from .models import (
    Project,
    ProjectMilestone,
    ProjectSkillRequirement,
    ProjectTask,
    TaskStatus,
)
from .serializers import (
    ProjectMilestoneSerializer,
    ProjectSerializer,
    ProjectSkillRequirementSerializer,
    ProjectTaskSerializer,
)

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

    @action(detail=True, methods=["get", "post"])
    def requirements(self, request, pk=None):
        """List or upsert skill requirements for a specific project."""
        project = self.get_object()
        if request.method == "GET":
            qs = project.skill_requirements.select_related("skill")
            return Response(ProjectSkillRequirementSerializer(qs, many=True).data)

        skill_id = request.data.get("skill")
        skill = Skill.objects.filter(id=skill_id, organization=project.organization).first()
        if not skill:
            return Response(
                {"detail": "Skill not found in organization."}, status=status.HTTP_404_NOT_FOUND
            )
        min_prof = max(1, min(5, int(request.data.get("minimum_proficiency", 3))))
        headcount = max(1, int(request.data.get("required_headcount", 1)))
        is_mandatory = bool(request.data.get("is_mandatory", True))
        req_obj, _ = ProjectSkillRequirement.objects.update_or_create(
            organization=project.organization,
            project=project,
            skill=skill,
            defaults={
                "minimum_proficiency": min_prof,
                "required_headcount": headcount,
                "is_mandatory": is_mandatory,
            },
        )
        return Response(
            ProjectSkillRequirementSerializer(req_obj).data, status=status.HTTP_201_CREATED
        )

    @action(
        detail=True,
        methods=["post"],
        url_path="import-requirements",
        parser_classes=[MultiPartParser],
    )
    def import_requirements(self, request, pk=None):
        """Bulk import project skill requirements from a CSV file."""
        project = self.get_object()
        upload = request.FILES.get("file")
        if not upload:
            return Response(
                {"detail": "CSV file required under 'file'."}, status=status.HTTP_400_BAD_REQUEST
            )
        text = upload.read().decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))
        imported = 0
        for row in reader:
            skill_name = (row.get("skill_name") or "").strip()
            if not skill_name:
                continue
            skill_obj, _ = Skill.objects.get_or_create(
                organization=project.organization,
                normalized_name=" ".join(skill_name.lower().split()),
                defaults={"name": skill_name},
            )
            ProjectSkillRequirement.objects.update_or_create(
                organization=project.organization,
                project=project,
                skill=skill_obj,
                defaults={
                    "minimum_proficiency": max(1, min(5, int(row.get("minimum_proficiency") or 3))),
                    "required_headcount": max(1, int(row.get("required_headcount") or 1)),
                    "is_mandatory": str(row.get("is_mandatory", "true")).lower()
                    in ("1", "true", "yes"),
                },
            )
            imported += 1
        return Response({"imported_count": imported}, status=status.HTTP_200_OK)


class ProjectSkillRequirementViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """CRUD for project skill requirements."""

    queryset = ProjectSkillRequirement.objects.select_related("project", "skill")
    serializer_class = ProjectSkillRequirementSerializer
    permission_classes = [require_roles(*PROJECT_MANAGER_ROLES, read_only_authenticated=True)]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["project", "skill", "is_mandatory"]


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
