"""Core health check and metadata endpoints."""

from datetime import UTC, datetime

from drf_spectacular.utils import extend_schema
from rest_framework import permissions, serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthCheckSerializer(serializers.Serializer):
    """Schema representation for the health check payload."""

    status = serializers.CharField()
    service = serializers.CharField()
    version = serializers.CharField()
    timestamp = serializers.DateTimeField()


class HealthCheckView(APIView):
    """Public service health endpoint for load balancers and CI verification."""

    permission_classes = [permissions.AllowAny]
    serializer_class = HealthCheckSerializer

    @extend_schema(
        tags=["System"],
        summary="Service Health Check",
        responses={200: HealthCheckSerializer},
    )
    def get(self, request):
        return Response(
            {
                "status": "ok",
                "service": "skillsync-ai-backend",
                "version": "0.1.0",
                "timestamp": datetime.now(UTC).isoformat(),
            },
            status=status.HTTP_200_OK,
        )
