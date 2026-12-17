"""Employee domain API routes."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import DepartmentViewSet, EmployeeViewSet, OrgChartView, TeamViewSet

router = DefaultRouter()
router.register("departments", DepartmentViewSet, basename="department")
router.register("teams", TeamViewSet, basename="team")
router.register("", EmployeeViewSet, basename="employee")

urlpatterns = [
    path("org-chart/", OrgChartView.as_view(), name="employee-org-chart"),
    path("", include(router.urls)),
]
