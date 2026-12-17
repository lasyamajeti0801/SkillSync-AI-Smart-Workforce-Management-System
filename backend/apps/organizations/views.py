"""API views for organization registration, profile, branches, and settings."""

from drf_spectacular.utils import extend_schema
from rest_framework import generics, permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Branch, OrganizationSettings
from .serializers import (
    BranchSerializer,
    OrganizationRegistrationSerializer,
    OrganizationSerializer,
    OrganizationSettingsSerializer,
)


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

    def get_object(self):
        return self.request.user.organization


class OrganizationSettingsView(generics.RetrieveUpdateAPIView):
    """Retrieve or update the authenticated user's organization settings."""

    serializer_class = OrganizationSettingsSerializer

    def get_object(self):
        settings_obj, _ = OrganizationSettings.objects.get_or_create(
            organization=self.request.user.organization
        )
        return settings_obj


class BranchViewSet(viewsets.ModelViewSet):
    """CRUD operations for branches belonging to the current tenant organization."""

    serializer_class = BranchSerializer

    def get_queryset(self):
        if not self.request.user.organization_id:
            return Branch.objects.none()
        return Branch.objects.filter(organization_id=self.request.user.organization_id)

    def perform_create(self, serializer):
        serializer.save(organization=self.request.user.organization)
