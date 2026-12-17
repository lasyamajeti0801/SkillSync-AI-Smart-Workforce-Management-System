"""Organization API routes."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    BranchViewSet,
    OrganizationProfileView,
    OrganizationRegistrationView,
    OrganizationSettingsView,
)

router = DefaultRouter()
router.register("branches", BranchViewSet, basename="branch")

urlpatterns = [
    path("register/", OrganizationRegistrationView.as_view(), name="org-register"),
    path("profile/", OrganizationProfileView.as_view(), name="org-profile"),
    path("settings/", OrganizationSettingsView.as_view(), name="org-settings"),
    path("", include(router.urls)),
]
