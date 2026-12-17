"""JWT authentication, logout, and current-user profile views."""

from datetime import UTC, datetime

from drf_spectacular.utils import extend_schema
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .models import UserSession
from .serializers import (
    LogoutSerializer,
    SkillSyncTokenObtainPairSerializer,
    UserSessionSerializer,
    UserSummarySerializer,
)


class LoginView(TokenObtainPairView):
    """Authenticate with email and password to receive JWT access/refresh tokens."""

    permission_classes = [permissions.AllowAny]
    serializer_class = SkillSyncTokenObtainPairSerializer

    @extend_schema(tags=["Authentication"], summary="Login with Email & Password")
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class LogoutView(APIView):
    """Blacklist the provided refresh token and revoke the tracked UserSession."""

    serializer_class = LogoutSerializer

    @extend_schema(tags=["Authentication"], summary="Logout and Revoke Refresh Token")
    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        raw_token = serializer.validated_data["refresh"]
        try:
            token = RefreshToken(raw_token)
            jti = str(token.get("jti", ""))
            token.blacklist()
            if jti:
                UserSession.objects.filter(jti=jti, user=request.user).update(is_revoked=True)
        except TokenError:
            return Response(
                {"detail": "Invalid or expired refresh token."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response({"detail": "Successfully logged out."}, status=status.HTTP_200_OK)


class CurrentUserView(generics.RetrieveAPIView):
    """Return the authenticated user's profile and active organization info."""

    serializer_class = UserSummarySerializer

    @extend_schema(tags=["Authentication"], summary="Get Current Authenticated User")
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def get_object(self):
        return self.request.user


class SkillSyncTokenRefreshView(TokenRefreshView):
    """Rotate JWT refresh tokens while checking and updating tracked UserSessions."""

    permission_classes = [permissions.AllowAny]

    @extend_schema(tags=["Authentication"], summary="Refresh and Rotate JWT Tokens")
    def post(self, request, *args, **kwargs):
        raw_refresh = request.data.get("refresh")
        old_jti = None
        if raw_refresh:
            try:
                old_token = RefreshToken(raw_refresh)
                old_jti = str(old_token.get("jti", ""))
                if old_jti and UserSession.objects.filter(jti=old_jti, is_revoked=True).exists():
                    return Response(
                        {"detail": "Session has been revoked."},
                        status=status.HTTP_401_UNAUTHORIZED,
                    )
            except TokenError:
                pass

        response = super().post(request, *args, **kwargs)
        if response.status_code == 200 and "refresh" in response.data:
            new_token = RefreshToken(response.data["refresh"])
            new_jti = str(new_token["jti"])
            exp_ts = new_token.get("exp")
            expires_at = datetime.fromtimestamp(exp_ts, tz=UTC)
            old_session = UserSession.objects.filter(jti=old_jti).first() if old_jti else None
            if old_session:
                old_session.is_revoked = True
                old_session.save(update_fields=["is_revoked"])
                UserSession.objects.create(
                    user=old_session.user,
                    jti=new_jti,
                    ip_address=old_session.ip_address,
                    user_agent=old_session.user_agent,
                    expires_at=expires_at,
                )
        return response


class SessionListView(generics.ListAPIView):
    """List tracked sessions for the currently authenticated user."""

    serializer_class = UserSessionSerializer

    def get_queryset(self):
        return UserSession.objects.filter(user=self.request.user)


class SessionRevokeView(APIView):
    """Revoke a specific session belonging to the authenticated user."""

    @extend_schema(tags=["Authentication"], summary="Revoke User Session")
    def post(self, request, pk):
        session = UserSession.objects.filter(id=pk, user=request.user).first()
        if not session:
            return Response({"detail": "Session not found."}, status=status.HTTP_404_NOT_FOUND)

        session.is_revoked = True
        session.save(update_fields=["is_revoked"])

        outstanding = OutstandingToken.objects.filter(jti=session.jti).first()
        if outstanding:
            BlacklistedToken.objects.get_or_create(token=outstanding)

        return Response({"detail": "Session revoked."}, status=status.HTTP_200_OK)
