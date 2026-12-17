"""API views for centralized skill library and category taxonomy."""

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.models import UserRole
from apps.accounts.permissions import require_roles
from apps.organizations.tenant import TenantScopedViewSetMixin

from .models import Skill, SkillCategory, SkillType
from .serializers import SkillCategorySerializer, SkillSerializer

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
