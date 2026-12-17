"""URL routing for workforce analytics endpoints."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AIModelVersionView,
    ModelExplainabilityView,
    OrganizationPolicyViewSet,
    SkillClustersView,
    TrainingPredictionsView,
    WorkforceAnalyticsOverviewView,
    WorkforceAssistantView,
    WorkforceExcelReportView,
    WorkforceForecastView,
    WorkforcePdfReportView,
)

router = DefaultRouter()
router.register("policies", OrganizationPolicyViewSet, basename="organization-policy")

urlpatterns = [
    path("overview/", WorkforceAnalyticsOverviewView.as_view(), name="analytics-overview"),
    path("reports/pdf/", WorkforcePdfReportView.as_view(), name="analytics-report-pdf"),
    path("reports/excel/", WorkforceExcelReportView.as_view(), name="analytics-report-excel"),
    path("skill-clusters/", SkillClustersView.as_view(), name="analytics-skill-clusters"),
    path(
        "training-predictions/",
        TrainingPredictionsView.as_view(),
        name="analytics-training-predictions",
    ),
    path("forecasts/", WorkforceForecastView.as_view(), name="analytics-forecasts"),
    path("explainability/", ModelExplainabilityView.as_view(), name="analytics-explainability"),
    path("model-versions/", AIModelVersionView.as_view(), name="analytics-model-versions"),
    path("assistant/", WorkforceAssistantView.as_view(), name="analytics-assistant"),
    path("", include(router.urls)),
]
