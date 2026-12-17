"""Authentication API routes."""

from django.urls import path

from .views import (
    CurrentUserView,
    LoginView,
    LogoutView,
    MyPermissionsView,
    PasswordChangeView,
    PasswordResetConfirmView,
    PasswordResetRequestView,
    RolePermissionMatrixView,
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
    path(
        "password-reset/request/",
        PasswordResetRequestView.as_view(),
        name="auth-password-reset-request",
    ),
    path(
        "password-reset/confirm/",
        PasswordResetConfirmView.as_view(),
        name="auth-password-reset-confirm",
    ),
    path("password-change/", PasswordChangeView.as_view(), name="auth-password-change"),
    path("permissions/my/", MyPermissionsView.as_view(), name="auth-my-permissions"),
    path("permissions/matrix/", RolePermissionMatrixView.as_view(), name="auth-permissions-matrix"),
]
