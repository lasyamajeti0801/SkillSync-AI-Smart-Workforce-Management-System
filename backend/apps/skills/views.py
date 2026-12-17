"""API views for centralized skill library and category taxonomy."""

from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework import filters, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from ai_engine.skill_analysis.gap_analyzer import (
    aggregate_department_skill_gaps,
    analyze_employee_skill_gap,
)
from apps.accounts.models import UserRole
from apps.accounts.permissions import require_roles
from apps.employees.models import Department, Employee
from apps.organizations.tenant import TenantScopedViewSetMixin

from .models import EmployeeSkill, Skill, SkillCategory, SkillType
from .proficiency import PROFICIENCY_RUBRIC
from .serializers import EmployeeSkillSerializer, SkillCategorySerializer, SkillSerializer

DEFAULT_TAXONOMY = [
    (
        "Backend Engineering",
        SkillType.TECHNICAL,
        [("Python", ["py"]), ("Django", ["drf"]), ("PostgreSQL", ["postgres", "psql"])],
    ),
    (
        "Frontend Engineering",
        SkillType.TECHNICAL,
        [("React", ["reactjs"]), ("TypeScript", ["ts"]), ("Tailwind CSS", ["tailwind"])],
    ),
    (
        "AI & Machine Learning",
        SkillType.TECHNICAL,
        [("PyTorch", ["torch"]), ("Scikit-learn", ["sklearn"]), ("NLP", ["spacy"])],
    ),
    (
        "Cloud & DevOps",
        SkillType.TECHNICAL,
        [("Docker", []), ("Kubernetes", ["k8s"]), ("CI/CD", ["github actions"])],
    ),
    (
        "Leadership & Communication",
        SkillType.SOFT,
        [("Technical Leadership", []), ("Stakeholder Communication", [])],
    ),
]


class SkillCategoryViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """CRUD for tenant-scoped skill categories."""

    queryset = SkillCategory.objects.all()
    serializer_class = SkillCategorySerializer
    permission_classes = [
        require_roles(
            UserRole.ORG_ADMIN,
            UserRole.HR_MANAGER,
            UserRole.TRAINING_COORDINATOR,
            read_only_authenticated=True,
        )
    ]
    filter_backends = [filters.SearchFilter]
    search_fields = ["name", "slug"]


class SkillViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """CRUD, search, alias resolution, and default taxonomy seeding for skills."""

    queryset = Skill.objects.select_related("category")
    serializer_class = SkillSerializer
    permission_classes = [
        require_roles(
            UserRole.ORG_ADMIN,
            UserRole.HR_MANAGER,
            UserRole.TRAINING_COORDINATOR,
            read_only_authenticated=True,
        )
    ]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["category", "skill_type", "is_active"]
    search_fields = ["name", "normalized_name", "description"]
    ordering_fields = ["name", "created_at"]

    @action(detail=False, methods=["get"])
    def resolve(self, request):
        """Resolve a skill query string against canonical names and aliases."""
        query = " ".join((request.query_params.get("q") or "").strip().lower().split())
        if not query:
            return Response({"match": None})
        skills = self.get_queryset().filter(is_active=True)
        for skill in skills:
            aliases = [str(a).strip().lower() for a in (skill.aliases or [])]
            if skill.normalized_name == query or query in aliases:
                return Response({"match": SkillSerializer(skill).data})
        return Response({"match": None})

    @action(detail=False, methods=["post"], url_path="seed-defaults")
    def seed_defaults(self, request):
        """Populate baseline technical and soft skills for the tenant if absent."""
        org = self.get_tenant_organization()
        created_skills = 0
        for cat_name, s_type, items in DEFAULT_TAXONOMY:
            cat, _ = SkillCategory.objects.get_or_create(organization=org, name=cat_name)
            for skill_name, aliases in items:
                norm = " ".join(skill_name.lower().split())
                _, created = Skill.objects.get_or_create(
                    organization=org,
                    normalized_name=norm,
                    defaults={
                        "category": cat,
                        "name": skill_name,
                        "skill_type": s_type,
                        "aliases": aliases,
                    },
                )
                if created:
                    created_skills += 1
        return Response({"created_skills": created_skills}, status=status.HTTP_200_OK)


class EmployeeSkillViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """Map employees to skills, update proficiency levels, and bulk assign skills."""

    queryset = EmployeeSkill.objects.select_related("employee", "skill", "skill__category")
    serializer_class = EmployeeSkillSerializer
    permission_classes = [
        require_roles(
            UserRole.ORG_ADMIN,
            UserRole.HR_MANAGER,
            UserRole.PROJECT_MANAGER,
            UserRole.EMPLOYEE,
            read_only_authenticated=True,
        )
    ]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ["employee", "skill", "proficiency_level", "verified_by_assessment"]
    ordering_fields = ["proficiency_level", "years_used"]

    def _assert_can_modify_employee(self, employee: Employee):
        user = self.request.user
        if user.role == UserRole.EMPLOYEE:
            if employee.user_id != user.id and employee.email != user.email:
                raise PermissionDenied("Employees may only modify their own skill mappings.")

    def perform_create(self, serializer):
        org = self.get_tenant_organization()
        employee = serializer.validated_data["employee"]
        self._assert_can_modify_employee(employee)
        serializer.save(organization=org)

    def perform_update(self, serializer):
        self._assert_can_modify_employee(serializer.instance.employee)
        serializer.save()

    @action(detail=False, methods=["post"], url_path="bulk-assign")
    def bulk_assign(self, request):
        """Upsert multiple skill mappings for a single employee."""
        org = self.get_tenant_organization()
        employee_id = request.data.get("employee")
        items = request.data.get("skills", [])
        employee = Employee.objects.filter(id=employee_id, organization=org).first()
        if not employee:
            return Response({"detail": "Employee not found."}, status=status.HTTP_404_NOT_FOUND)
        self._assert_can_modify_employee(employee)

        saved = []
        for item in items:
            skill = Skill.objects.filter(id=item.get("skill"), organization=org).first()
            if not skill:
                continue
            level = max(1, min(5, int(item.get("proficiency_level", 1))))
            obj, _ = EmployeeSkill.objects.update_or_create(
                organization=org,
                employee=employee,
                skill=skill,
                defaults={
                    "proficiency_level": level,
                    "years_used": item.get("years_used", 1.0),
                },
            )
            saved.append(obj)

        return Response(EmployeeSkillSerializer(saved, many=True).data, status=status.HTTP_200_OK)


class ProficiencyRubricView(APIView):
    """Return standardized 5-level proficiency rubric definitions."""

    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(tags=["Skills"], summary="Get Proficiency Level Rubric")
    def get(self, request):
        return Response({"levels": PROFICIENCY_RUBRIC}, status=status.HTTP_200_OK)


class SkillMatrixView(APIView):
    """Return employee x skill proficiency matrix for heatmap visualization."""

    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(tags=["Skills"], summary="Get Interactive Skill Matrix")
    def get(self, request):
        if not request.user.organization_id:
            return Response(
                {"detail": "No organization assigned."}, status=status.HTTP_400_BAD_REQUEST
            )
        org_id = request.user.organization_id
        dept_id = request.query_params.get("department")

        skills = list(
            Skill.objects.filter(organization_id=org_id, is_active=True).order_by("name")[:25]
        )
        emp_qs = (
            Employee.objects.filter(organization_id=org_id)
            .select_related("department")
            .prefetch_related("employee_skills")
            .order_by("last_name", "first_name")
        )
        if dept_id:
            emp_qs = emp_qs.filter(department_id=dept_id)

        rows = []
        for emp in emp_qs:
            levels = {str(es.skill_id): es.proficiency_level for es in emp.employee_skills.all()}
            rows.append(
                {
                    "employee_id": str(emp.id),
                    "employee_code": emp.employee_code,
                    "employee_name": emp.full_name,
                    "department_name": emp.department.name if emp.department else None,
                    "levels": levels,
                }
            )

        return Response(
            {
                "skills": [
                    {"id": str(s.id), "name": s.name, "skill_type": s.skill_type} for s in skills
                ],
                "rows": rows,
            },
            status=status.HTTP_200_OK,
        )


class SkillGapAnalysisView(APIView):
    """Calculate an employee's skill gap against target skill requirements."""

    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(tags=["Skills"], summary="Analyze Employee Skill Gap")
    def post(self, request):
        if not request.user.organization_id:
            return Response(
                {"detail": "No organization assigned."}, status=status.HTTP_400_BAD_REQUEST
            )
        org = request.user.organization
        employee_id = request.data.get("employee_id")
        required_skills = request.data.get("required_skills", {})
        if not isinstance(required_skills, dict) or not required_skills:
            return Response(
                {
                    "detail": "required_skills must be a non-empty mapping of skill name to level (1-5)."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        employee = Employee.objects.filter(id=employee_id, organization=org).first()
        if not employee:
            return Response({"detail": "Employee not found."}, status=status.HTTP_404_NOT_FOUND)

        emp_skills = {
            es.skill.name: es.proficiency_level
            for es in EmployeeSkill.objects.filter(
                organization=org, employee=employee
            ).select_related("skill")
        }
        report = analyze_employee_skill_gap(emp_skills, required_skills)
        report["employee"] = {"id": str(employee.id), "full_name": employee.full_name}
        return Response(report, status=status.HTTP_200_OK)


class DepartmentSkillGapReportView(APIView):
    """Generate department-level skill gap report against top organizational benchmarks."""

    permission_classes = [
        require_roles(
            UserRole.ORG_ADMIN,
            UserRole.HR_MANAGER,
            UserRole.PROJECT_MANAGER,
            UserRole.TRAINING_COORDINATOR,
        )
    ]

    @extend_schema(tags=["Skills"], summary="Department Skill Gap Report")
    def get(self, request):
        if not request.user.organization_id:
            return Response(
                {"detail": "No organization assigned."}, status=status.HTTP_400_BAD_REQUEST
            )
        org = request.user.organization
        dept_id = request.query_params.get("department")
        target_level = int(request.query_params.get("target_level", 3))

        depts = Department.objects.filter(organization=org)
        if dept_id:
            depts = depts.filter(id=dept_id)

        top_skills = list(
            Skill.objects.filter(organization=org, is_active=True).order_by("name")[:10]
        )
        benchmark = {s.name: max(1, min(5, target_level)) for s in top_skills}

        reports = []
        for dept in depts:
            emps = Employee.objects.filter(organization=org, department=dept).prefetch_related(
                "employee_skills__skill"
            )
            emp_payload = [
                {
                    "employee_id": str(e.id),
                    "employee_name": e.full_name,
                    "skills": {
                        es.skill.name: es.proficiency_level for es in e.employee_skills.all()
                    },
                }
                for e in emps
            ]
            summary = aggregate_department_skill_gaps(emp_payload, benchmark)
            summary["department_id"] = str(dept.id)
            summary["department_name"] = dept.name
            summary["department_code"] = dept.code
            reports.append(summary)

        return Response(
            {"benchmark_skills": benchmark, "departments": reports}, status=status.HTTP_200_OK
        )
