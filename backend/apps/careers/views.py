"""API views for career path configuration and AI career roadmap generation."""

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from ai_engine.employee_matching.matcher import (
    EmployeeCandidate,
    EmployeeMatcher,
    EmployeeSkillItem,
    RequiredSkillSpec,
)
from apps.accounts.models import UserRole
from apps.accounts.permissions import require_roles
from apps.employees.models import Employee
from apps.organizations.tenant import TenantScopedViewSetMixin

from .models import CareerPath, CareerRoadmap, InternalJobPosting
from .serializers import (
    CareerPathSerializer,
    CareerRoadmapSerializer,
    InternalJobPostingSerializer,
)

CAREER_ADMIN_ROLES = (
    UserRole.SUPER_ADMIN,
    UserRole.ORG_ADMIN,
    UserRole.HR_MANAGER,
    UserRole.TRAINING_COORDINATOR,
)


class CareerPathViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """CRUD for organization career path role blueprints."""

    queryset = CareerPath.objects.all()
    serializer_class = CareerPathSerializer
    permission_classes = [require_roles(*CAREER_ADMIN_ROLES, read_only_authenticated=True)]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ["department_name", "seniority_level", "is_active"]
    search_fields = ["role_title", "description"]


class CareerRoadmapViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """View and generate personalized employee career development roadmaps."""

    queryset = CareerRoadmap.objects.select_related("employee", "target_path")
    serializer_class = CareerRoadmapSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role in CAREER_ADMIN_ROLES:
            return qs
        return qs.filter(employee__user=self.request.user)

    @action(detail=False, methods=["post"])
    def recommend(self, request):
        """Evaluate career paths against employee skills and create top development roadmap."""
        org = self.get_tenant_organization()
        employee_id = request.data.get("employee_id")
        if employee_id and request.user.role in CAREER_ADMIN_ROLES:
            employee = Employee.objects.filter(id=employee_id, organization=org).first()
        else:
            employee = Employee.objects.filter(organization=org, user=request.user).first()

        if not employee:
            return Response(
                {"detail": "Employee profile required for career recommendations."},
                status=status.HTTP_404_NOT_FOUND,
            )

        career_goal = str(request.data.get("career_goal", "")).strip()
        paths = list(CareerPath.objects.filter(organization=org, is_active=True))
        if not paths:
            return Response({"recommendations": [], "saved_roadmap": None})

        candidate = EmployeeCandidate(
            employee_id=str(employee.id),
            full_name=employee.full_name,
            employee_code=employee.employee_code,
            years_of_experience=float(employee.years_of_experience or 0),
            availability_percentage=100,
            skills=[
                EmployeeSkillItem(name=es.skill.name, proficiency=es.proficiency_level)
                for es in employee.employee_skills.select_related("skill").all()
            ],
        )
        matcher = EmployeeMatcher()
        recommendations: list[dict] = []

        for path in paths:
            reqs = []
            for item in path.required_skills:
                if isinstance(item, dict):
                    reqs.append(
                        RequiredSkillSpec(
                            name=str(item.get("skill_name", "")),
                            minimum_proficiency=int(item.get("minimum_proficiency", 3)),
                            is_mandatory=True,
                        )
                    )
                else:
                    reqs.append(RequiredSkillSpec(name=str(item), minimum_proficiency=3))

            res = matcher.match_candidate(
                candidate=candidate,
                requirements=reqs,
                min_experience_years=float(path.min_years_experience or 0),
                required_allocation_pct=100,
            )
            missing = [m["required_skill"] for m in res.matched_skills if not m["met"]]
            milestones = [
                f"Raise '{sk}' to target proficiency level" for sk in missing
            ] or ["Complete stretch project mentoring in target role"]

            recommendations.append(
                {
                    "path_id": str(path.id),
                    "role_title": path.role_title,
                    "seniority_level": path.seniority_level,
                    "department_name": path.department_name,
                    "readiness_score": res.overall_score,
                    "missing_skills": missing,
                    "milestones": milestones,
                }
            )

        recommendations.sort(key=lambda r: r["readiness_score"], reverse=True)
        top = recommendations[0]
        top_path = next(p for p in paths if str(p.id) == top["path_id"])
        roadmap = CareerRoadmap.objects.create(
            organization=org,
            employee=employee,
            target_path=top_path,
            career_goal=career_goal or f"Advance to {top_path.role_title}",
            readiness_score=top["readiness_score"],
            missing_skills=top["missing_skills"],
            recommended_milestones=top["milestones"],
        )
        return Response(
            {
                "employee_id": str(employee.id),
                "advisory_only": True,
                "recommendations": recommendations,
                "saved_roadmap": CareerRoadmapSerializer(roadmap).data,
            },
            status=status.HTTP_201_CREATED,
        )


class InternalJobPostingViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """CRUD and search for tenant-scoped internal mobility job openings."""

    queryset = InternalJobPosting.objects.all()
    serializer_class = InternalJobPostingSerializer
    permission_classes = [
        require_roles(
            UserRole.SUPER_ADMIN,
            UserRole.ORG_ADMIN,
            UserRole.HR_MANAGER,
            UserRole.PROJECT_MANAGER,
            read_only_authenticated=True,
        )
    ]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ["department_name", "is_open"]
    search_fields = ["title", "code", "description"]
