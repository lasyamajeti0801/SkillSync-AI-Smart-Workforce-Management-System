"""API views for organization registration, profile, branches, and settings."""

from django.contrib.auth import get_user_model
from django.db.models import Count
from drf_spectacular.utils import extend_schema
from rest_framework import generics, permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import UserRole
from apps.accounts.permissions import IsOrgAdmin, IsSuperAdmin, require_roles

from .models import Branch, Organization, OrganizationSettings, SubscriptionPlan
from .serializers import (
    BranchSerializer,
    OrganizationRegistrationSerializer,
    OrganizationSerializer,
    OrganizationSettingsSerializer,
)
from .tenant import TenantScopedViewSetMixin


class OrganizationRegistrationView(APIView):
    """Public multi-tenant onboarding endpoint creating an organization and admin user."""

    permission_classes = [permissions.AllowAny]
    serializer_class = OrganizationRegistrationSerializer

    @extend_schema(tags=["Organizations"], summary="Register Organization")
    def post(self, request):
        serializer = OrganizationRegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = serializer.save()
        org = result["organization"]
        admin_user = result["admin_user"]
        return Response(
            {
                "organization": OrganizationSerializer(org).data,
                "admin_user": {
                    "id": str(admin_user.id),
                    "email": admin_user.email,
                    "role": admin_user.role,
                    "full_name": admin_user.full_name,
                },
            },
            status=status.HTTP_201_CREATED,
        )


class OrganizationProfileView(generics.RetrieveUpdateAPIView):
    """Retrieve or update the authenticated user's organization profile."""

    serializer_class = OrganizationSerializer
    permission_classes = [require_roles(UserRole.ORG_ADMIN, read_only_authenticated=True)]

    def get_object(self):
        return self.request.user.organization


class OrganizationSettingsView(generics.RetrieveUpdateAPIView):
    """Retrieve or update the authenticated user's organization settings."""

    serializer_class = OrganizationSettingsSerializer
    permission_classes = [IsOrgAdmin]

    def get_object(self):
        settings_obj, _ = OrganizationSettings.objects.get_or_create(
            organization=self.request.user.organization
        )
        return settings_obj


class BranchViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """CRUD operations for branches belonging to the current tenant organization."""

    queryset = Branch.objects.all()
    serializer_class = BranchSerializer
    permission_classes = [
        require_roles(UserRole.ORG_ADMIN, UserRole.HR_MANAGER, read_only_authenticated=True)
    ]


class OrgAdminOverviewView(APIView):
    """Live metrics and summary for Organization Administrators."""

    permission_classes = [IsOrgAdmin]

    @extend_schema(tags=["Organizations"], summary="Organization Overview Metrics")
    def get(self, request):
        org = request.user.organization
        if not org:
            return Response(
                {"detail": "No organization assigned."}, status=status.HTTP_400_BAD_REQUEST
            )
        User = get_user_model()
        users_qs = User.objects.filter(organization=org)
        role_counts = {
            row["role"]: row["total"] for row in users_qs.values("role").annotate(total=Count("id"))
        }
        return Response(
            {
                "organization": OrganizationSerializer(org).data,
                "metrics": {
                    "total_users": users_qs.count(),
                    "active_users": users_qs.filter(is_active=True).count(),
                    "branches_count": org.branches.count(),
                    "role_breakdown": role_counts,
                },
            },
            status=status.HTTP_200_OK,
        )


class SuperAdminOverviewView(APIView):
    """Platform-wide governance overview for Super Administrators."""

    permission_classes = [IsSuperAdmin]

    @extend_schema(tags=["Organizations"], summary="Platform Super Admin Overview")
    def get(self, request):
        User = get_user_model()
        orgs = Organization.objects.all().order_by("-created_at")
        plan_breakdown = {
            row["subscription_plan"]: row["total"]
            for row in orgs.values("subscription_plan").annotate(total=Count("id"))
        }
        return Response(
            {
                "total_organizations": orgs.count(),
                "active_organizations": orgs.filter(is_active=True).count(),
                "total_users": User.objects.count(),
                "active_users": User.objects.filter(is_active=True).count(),
                "subscription_breakdown": plan_breakdown,
                "organizations": [
                    {
                        "id": str(o.id),
                        "name": o.name,
                        "slug": o.slug,
                        "subscription_plan": o.subscription_plan,
                        "is_active": o.is_active,
                        "users_count": o.users.count(),
                        "branches_count": o.branches.count(),
                    }
                    for o in orgs
                ],
            },
            status=status.HTTP_200_OK,
        )


class PlatformOrganizationManageView(APIView):
    """Update subscription plan or active status for a tenant organization (Super Admin)."""

    permission_classes = [IsSuperAdmin]

    @extend_schema(tags=["Organizations"], summary="Manage Organization Subscription")
    def patch(self, request, pk):
        org = Organization.objects.filter(id=pk).first()
        if not org:
            return Response({"detail": "Organization not found."}, status=status.HTTP_404_NOT_FOUND)
        plan = request.data.get("subscription_plan")
        if plan is not None:
            if plan not in SubscriptionPlan.values:
                return Response(
                    {"detail": "Invalid subscription plan."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            org.subscription_plan = plan
        if "is_active" in request.data:
            org.is_active = bool(request.data["is_active"])
        org.save()
        return Response(OrganizationSerializer(org).data, status=status.HTTP_200_OK)
