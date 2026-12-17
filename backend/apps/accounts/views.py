"""JWT authentication, logout, and current-user profile views."""

from drf_spectacular.utils import extend_schema
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import UserSession
from .serializers import (
    LogoutSerializer,
    SkillSyncTokenObtainPairSerializer,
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
