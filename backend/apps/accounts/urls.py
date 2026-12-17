"""Authentication API routes."""

from django.urls import path

from .views import (
    CurrentUserView,
    LoginView,
    LogoutView,
    SessionListView,
    SessionRevokeView,
    SkillSyncTokenRefreshView,
)

urlpatterns = [
    path("login/", LoginView.as_view(), name="auth-login"),
    path("refresh/", SkillSyncTokenRefreshView.as_view(), name="auth-refresh"),
    path("logout/", LogoutView.as_view(), name="auth-logout"),
    path("me/", CurrentUserView.as_view(), name="auth-me"),
    path("sessions/", SessionListView.as_view(), name="auth-sessions"),
    path("sessions/<uuid:pk>/revoke/", SessionRevokeView.as_view(), name="auth-session-revoke"),
]
