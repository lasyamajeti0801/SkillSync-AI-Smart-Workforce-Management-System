"""Root URL configuration for SkillSync AI."""

from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/schema/", SpectacularAPIView.as_view(), name="api-schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="api-schema"), name="api-docs"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="api-schema"), name="api-redoc"),
    path("api/v1/", include("apps.core.urls")),
    path("api/v1/auth/", include("apps.accounts.urls")),
    path("api/v1/organizations/", include("apps.organizations.urls")),
    path("api/v1/employees/", include("apps.employees.urls")),
    path("api/v1/skills/", include("apps.skills.urls")),
    path("api/v1/assessments/", include("apps.assessments.urls")),
    path("api/v1/projects/", include("apps.projects.urls")),
    path("api/v1/training/", include("apps.training.urls")),
    path("api/v1/certifications/", include("apps.certifications.urls")),
    path("api/v1/performance/", include("apps.performance.urls")),
    path("api/v1/analytics/", include("apps.analytics.urls")),
    path("api/v1/careers/", include("apps.careers.urls")),
    path("api/v1/notifications/", include("apps.notifications.urls")),
    path("api/v1/audit/", include("apps.audit.urls")),
]
