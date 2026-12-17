"""URL routing for performance management APIs."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import PerformanceGoalViewSet, PerformanceIndicatorViewSet, PerformanceReviewViewSet

router = DefaultRouter()
router.register("indicators", PerformanceIndicatorViewSet, basename="performance-indicator")
router.register("goals", PerformanceGoalViewSet, basename="performance-goal")
router.register("reviews", PerformanceReviewViewSet, basename="performance-review")

urlpatterns = [
    path("", include(router.urls)),
]
