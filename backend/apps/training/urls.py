"""URL routing for training management APIs."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    TrainingCalendarView,
    TrainingCourseViewSet,
    TrainingEnrollmentViewSet,
    TrainingRecommendationView,
)

router = DefaultRouter()
router.register("courses", TrainingCourseViewSet, basename="training-course")
router.register("enrollments", TrainingEnrollmentViewSet, basename="training-enrollment")

urlpatterns = [
    path("calendar/", TrainingCalendarView.as_view(), name="training-calendar"),
    path("recommendations/", TrainingRecommendationView.as_view(), name="training-recommendations"),
    path("", include(router.urls)),
]
