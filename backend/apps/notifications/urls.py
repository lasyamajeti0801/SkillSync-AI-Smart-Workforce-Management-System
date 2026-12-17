"""URL routing for notifications REST endpoints."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import NotificationPreferenceView, NotificationViewSet, TrainingReminderDispatchView

router = DefaultRouter()
router.register("", NotificationViewSet, basename="notification")

urlpatterns = [
    path("preferences/", NotificationPreferenceView.as_view(), name="notification-preferences"),
    path(
        "dispatch-training-reminders/",
        TrainingReminderDispatchView.as_view(),
        name="dispatch-training-reminders",
    ),
    path("", include(router.urls)),
]
