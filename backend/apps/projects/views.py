"""API views for project lifecycle, milestones, and tasks."""

import csv
import io

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response

from ai_engine.employee_matching.matcher import (
    EmployeeCandidate,
    EmployeeMatcher,
    EmployeeSkillItem,
    RequiredSkillSpec,
)
from ai_engine.optimization.allocator import (
    AllocationCandidate,
    ProjectDemand,
    ResourceAllocationOptimizer,
)
from apps.accounts.models import UserRole
from apps.accounts.permissions import require_roles
from apps.employees.availability import compute_employee_workload, sync_employee_availability
from apps.employees.models import Employee, EmploymentStatus
from apps.notifications.email_service import notify_user
from apps.notifications.models import NotificationCategory
from apps.organizations.tenant import TenantScopedViewSetMixin
from apps.skills.models import Skill

from .models import (
    AssignmentStatus,
    Project,
    ProjectAssignment,
    ProjectMilestone,
    ProjectPriority,
    ProjectSkillRequirement,
    ProjectStatus,
    ProjectTask,
    TaskStatus,
)
from .serializers import (
    ProjectAssignmentSerializer,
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

    @action(detail=True, methods=["get"])
    def recommendations(self, request, pk=None):
        """Return ranked explainable AI employee recommendations for a project."""
        project = self.get_object()
        limit = max(1, min(50, int(request.query_params.get("limit", 10))))
        min_exp = float(request.query_params.get("min_experience", 0))
        req_alloc = int(request.query_params.get("allocation_percentage", 50))

        requirements = [
            RequiredSkillSpec(
                name=req.skill.name,
                minimum_proficiency=req.minimum_proficiency,
                is_mandatory=req.is_mandatory,
            )
            for req in project.skill_requirements.select_related("skill").all()
        ]

        employees = (
            Employee.objects.filter(
                organization=project.organization,
                employment_status=EmploymentStatus.ACTIVE,
            )
            .select_related("user", "department")
            .prefetch_related("employee_skills__skill")
        )
        emp_lookup: dict[str, Employee] = {}
        candidates: list[EmployeeCandidate] = []
        for emp in employees:
            emp_id = str(emp.id)
            emp_lookup[emp_id] = emp
            candidates.append(
                EmployeeCandidate(
                    employee_id=emp_id,
                    full_name=emp.full_name,
                    employee_code=emp.employee_code,
                    department=emp.department.name if emp.department else "",
                    years_of_experience=float(emp.years_of_experience or 0),
                    availability_percentage=int(emp.availability_percentage),
                    skills=[
                        EmployeeSkillItem(
                            name=es.skill.name,
                            proficiency=es.proficiency_level,
                            verified=es.verified_by_assessment,
                        )
                        for es in emp.employee_skills.all()
                    ],
                )
            )

        matcher = EmployeeMatcher()
        ranked = matcher.rank_candidates(
            candidates=candidates,
            requirements=requirements,
            min_experience_years=min_exp,
            required_allocation_pct=req_alloc,
            limit=limit,
        )

        payload = []
        for item in ranked:
            emp = emp_lookup[item.employee_id]
            matched_names = [
                m["matched_employee_skill"]
                for m in item.matched_skills
                if m["matched_employee_skill"]
            ]
            payload.append(
                {
                    "employee_id": item.employee_id,
                    "employee_name": item.full_name,
                    "employee_code": item.employee_code,
                    "job_title": emp.job_title,
                    "department": item.department,
                    "availability_percentage": item.availability_percentage,
                    "match_score": item.overall_score,
                    "skill_match_score": round(item.proficiency_score * 100, 2),
                    "semantic_score": item.cosine_similarity,
                    "experience_score": item.experience_score,
                    "availability_score": item.availability_score,
                    "matched_skills": matched_names,
                    "missing_skills": item.missing_mandatory_skills,
                    "rationale": item.explanation,
                    "breakdown": item.matched_skills,
                }
            )

        return Response(
            {
                "project_id": str(project.id),
                "project_name": project.name,
                "advisory_only": True,
                "embedding_backend": matcher.engine.backend_name,
                "recommendations": payload,
            }
        )

    @action(detail=False, methods=["post"], url_path="optimize-allocations")
    def optimize_allocations(self, request):
        """Run Google OR-Tools constrained optimization across tenant projects and employees."""
        org = self.get_tenant_organization()
        project_ids = request.data.get("project_ids") or []
        min_alloc = max(10, min(100, int(request.data.get("min_allocation_pct", 25))))
        preferred_alloc = max(min_alloc, min(100, int(request.data.get("preferred_allocation_pct", 50))))

        projects_qs = Project.objects.filter(
            organization=org,
            status__in=[ProjectStatus.PLANNING, ProjectStatus.ACTIVE],
        ).prefetch_related("skill_requirements__skill")
        if project_ids:
            projects_qs = projects_qs.filter(id__in=project_ids)
        projects = list(projects_qs)

        employees = list(
            Employee.objects.filter(
                organization=org,
                employment_status=EmploymentStatus.ACTIVE,
            )
            .select_related("department")
            .prefetch_related("employee_skills__skill")
        )

        priority_weights = {
            ProjectPriority.LOW: 1.0,
            ProjectPriority.MEDIUM: 1.3,
            ProjectPriority.HIGH: 1.7,
            ProjectPriority.CRITICAL: 2.2,
        }

        matcher = EmployeeMatcher()
        match_scores: dict[tuple[str, str], float] = {}

        matcher_candidates = [
            EmployeeCandidate(
                employee_id=str(emp.id),
                full_name=emp.full_name,
                employee_code=emp.employee_code,
                department=emp.department.name if emp.department else "",
                years_of_experience=float(emp.years_of_experience or 0),
                availability_percentage=int(emp.availability_percentage),
                skills=[
                    EmployeeSkillItem(
                        name=es.skill.name,
                        proficiency=es.proficiency_level,
                        verified=es.verified_by_assessment,
                    )
                    for es in emp.employee_skills.all()
                ],
            )
            for emp in employees
        ]

        demands: list[ProjectDemand] = []
        for proj in projects:
            reqs = [
                RequiredSkillSpec(
                    name=req.skill.name,
                    minimum_proficiency=req.minimum_proficiency,
                    is_mandatory=req.is_mandatory,
                )
                for req in proj.skill_requirements.all()
            ]
            headcount = max(
                1,
                sum(r.required_headcount for r in proj.skill_requirements.all())
                if proj.skill_requirements.exists()
                else 2,
            )
            demands.append(
                ProjectDemand(
                    project_id=str(proj.id),
                    project_code=proj.code,
                    project_name=proj.name,
                    required_headcount=headcount,
                    priority_weight=priority_weights.get(proj.priority, 1.0),
                    preferred_allocation_pct=preferred_alloc,
                )
            )
            for mc in matcher_candidates:
                res = matcher.match_candidate(
                    candidate=mc,
                    requirements=reqs,
                    required_allocation_pct=preferred_alloc,
                )
                match_scores[(mc.employee_id, str(proj.id))] = res.overall_score

        opt_candidates = [
            AllocationCandidate(
                employee_id=str(emp.id),
                full_name=emp.full_name,
                employee_code=emp.employee_code,
                availability_percentage=int(emp.availability_percentage),
            )
            for emp in employees
        ]
        optimizer = ResourceAllocationOptimizer()
        plan = optimizer.optimize(
            candidates=opt_candidates,
            projects=demands,
            match_scores=match_scores,
            min_allocation_pct=min_alloc,
        )
        return Response(plan.to_dict(), status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"], url_path="propose-allocation")
    def propose_allocation(self, request, pk=None):
        """Create a proposed project allocation pending explicit manager approval."""
        project = self.get_object()
        employee_id = request.data.get("employee")
        employee = (
            Employee.objects.filter(id=employee_id, organization=project.organization)
            .prefetch_related("employee_skills__skill")
            .first()
        )
        if not employee:
            return Response(
                {"detail": "Employee not found in organization."}, status=status.HTTP_404_NOT_FOUND
            )

        alloc_pct = max(5, min(100, int(request.data.get("allocation_percentage", 50))))
        role_on_project = (request.data.get("role_on_project") or "Contributor").strip()[:120]

        reqs = [
            RequiredSkillSpec(
                name=r.skill.name,
                minimum_proficiency=r.minimum_proficiency,
                is_mandatory=r.is_mandatory,
            )
            for r in project.skill_requirements.select_related("skill").all()
        ]
        matcher = EmployeeMatcher()
        match_res = matcher.match_candidate(
            EmployeeCandidate(
                employee_id=str(employee.id),
                full_name=employee.full_name,
                employee_code=employee.employee_code,
                years_of_experience=float(employee.years_of_experience or 0),
                availability_percentage=int(employee.availability_percentage),
                skills=[
                    EmployeeSkillItem(name=es.skill.name, proficiency=es.proficiency_level)
                    for es in employee.employee_skills.all()
                ],
            ),
            requirements=reqs,
            required_allocation_pct=alloc_pct,
        )

        workload = compute_employee_workload(employee)
        would_overallocate = (workload["allocated_percentage"] + alloc_pct) > 100

        assignment, _ = ProjectAssignment.objects.update_or_create(
            organization=project.organization,
            project=project,
            employee=employee,
            defaults={
                "role_on_project": role_on_project,
                "allocation_percentage": alloc_pct,
                "status": AssignmentStatus.PROPOSED,
                "match_score": match_res.overall_score,
                "explanation": {
                    "rationale": match_res.explanation,
                    "cosine_similarity": match_res.cosine_similarity,
                    "would_overallocate": would_overallocate,
                },
                "approved_by": None,
            },
        )
        data = ProjectAssignmentSerializer(assignment).data
        return Response(
            {
                **data,
                "would_overallocate": would_overallocate,
                "current_allocated_percentage": workload["allocated_percentage"],
            },
            status=status.HTTP_201_CREATED,
        )


class ProjectAssignmentViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """Manage project allocations and explicit human manager approval workflow."""

    queryset = ProjectAssignment.objects.select_related("project", "employee", "approved_by")
    serializer_class = ProjectAssignmentSerializer
    permission_classes = [require_roles(*PROJECT_MANAGER_ROLES, read_only_authenticated=True)]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["project", "employee", "status"]

    @action(detail=True, methods=["post"])
    def decide(self, request, pk=None):
        """Approve or reject a proposed allocation and sync employee availability."""
        assignment = self.get_object()
        decision = str(request.data.get("decision", "")).strip().lower()
        if decision not in ("approve", "reject"):
            return Response(
                {"detail": "decision must be 'approve' or 'reject'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if decision == "approve":
            workload = compute_employee_workload(assignment.employee)
            other_allocated = workload["allocated_percentage"]
            if assignment.status == AssignmentStatus.APPROVED:
                other_allocated = max(0, other_allocated - assignment.allocation_percentage)
            allow_over = bool(request.data.get("allow_overallocation", False))
            if (other_allocated + assignment.allocation_percentage) > 100 and not allow_over:
                return Response(
                    {
                        "detail": "Approving allocation would exceed 100% employee capacity.",
                        "current_allocated": other_allocated,
                        "requested_allocation": assignment.allocation_percentage,
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )
            assignment.status = AssignmentStatus.APPROVED
        else:
            assignment.status = AssignmentStatus.REJECTED

        assignment.approved_by = request.user
        assignment.save(update_fields=["status", "approved_by"])
        new_avail = sync_employee_availability(assignment.employee)
        if assignment.employee.user:
            notify_user(
                organization=assignment.organization,
                recipient=assignment.employee.user,
                title=f"Project Allocation {assignment.status.title()}: {assignment.project.name}",
                message=(
                    f"Your {assignment.allocation_percentage}% allocation to "
                    f"{assignment.project.code} ({assignment.project.name}) has been "
                    f"{assignment.status} by {request.user.full_name}."
                ),
                category=NotificationCategory.PROJECT_ASSIGNMENT,
                metadata={"project_id": str(assignment.project_id), "status": assignment.status},
            )
        return Response(
            {
                **ProjectAssignmentSerializer(assignment).data,
                "employee_availability_percentage": new_avail,
            },
            status=status.HTTP_200_OK,
        )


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
