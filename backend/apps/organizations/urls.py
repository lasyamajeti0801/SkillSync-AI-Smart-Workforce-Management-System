"""Organization API routes."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    BranchViewSet,
    OrgAdminOverviewView,
    OrganizationProfileView,
    OrganizationRegistrationView,
    OrganizationSettingsView,
    PermissionsCatalogView,
    PlatformOrganizationManageView,
    RetentionCleanupView,
    SuperAdminOverviewView,
    SystemHealthView,
)

router = DefaultRouter()
router.register("branches", BranchViewSet, basename="branch")

urlpatterns = [
    path("register/", OrganizationRegistrationView.as_view(), name="org-register"),
    path("profile/", OrganizationProfileView.as_view(), name="org-profile"),
    path("settings/", OrganizationSettingsView.as_view(), name="org-settings"),
    path("overview/", OrgAdminOverviewView.as_view(), name="org-overview"),
    path("platform-overview/", SuperAdminOverviewView.as_view(), name="platform-overview"),
    path("system-health/", SystemHealthView.as_view(), name="system-health"),
    path("retention/apply/", RetentionCleanupView.as_view(), name="retention-apply"),
    path("permissions/", PermissionsCatalogView.as_view(), name="permissions-catalog"),
    path(
        "<uuid:pk>/subscription/",
        PlatformOrganizationManageView.as_view(),
        name="platform-org-manage",
    ),
    path("", include(router.urls)),
]
