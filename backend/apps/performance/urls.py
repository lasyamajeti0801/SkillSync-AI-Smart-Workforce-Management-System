"""URL routing for performance management APIs."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    FeedbackEntryViewSet,
    FeedbackSurveyViewSet,
    PerformanceGoalViewSet,
    PerformanceIndicatorViewSet,
    PerformanceReviewViewSet,
)

router = DefaultRouter()
router.register("indicators", PerformanceIndicatorViewSet, basename="performance-indicator")
router.register("goals", PerformanceGoalViewSet, basename="performance-goal")
router.register("reviews", PerformanceReviewViewSet, basename="performance-review")
router.register("feedback", FeedbackEntryViewSet, basename="feedback-entry")
router.register("surveys", FeedbackSurveyViewSet, basename="feedback-survey")

urlpatterns = [
    path("", include(router.urls)),
]
