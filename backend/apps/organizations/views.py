"""API views for organization registration, profile, branches, and settings."""

from drf_spectacular.utils import extend_schema
from rest_framework import generics, permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import UserRole
from apps.accounts.permissions import IsOrgAdmin, require_roles

from .models import Branch, OrganizationSettings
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
