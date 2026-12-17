"""URL routing for training management APIs."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import TrainingCalendarView, TrainingCourseViewSet

router = DefaultRouter()
router.register("courses", TrainingCourseViewSet, basename="training-course")

urlpatterns = [
    path("calendar/", TrainingCalendarView.as_view(), name="training-calendar"),
    path("", include(router.urls)),
]
