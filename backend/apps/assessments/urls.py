"""Assessment API routes."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AssessmentAttemptHistoryView,
    AssessmentQuestionViewSet,
    SkillAssessmentViewSet,
)

router = DefaultRouter()
router.register("questions", AssessmentQuestionViewSet, basename="assessment-question")
router.register("", SkillAssessmentViewSet, basename="assessment")

urlpatterns = [
    path("history/", AssessmentAttemptHistoryView.as_view(), name="assessment-history"),
    path("", include(router.urls)),
]
