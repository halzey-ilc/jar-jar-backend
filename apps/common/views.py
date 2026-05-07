from django.db import connection
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.redis_client import redis_ping
from apps.common.serializers import HealthCheckSerializer, ReadinessCheckSerializer


class HealthCheckAPIView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        responses={200: HealthCheckSerializer},
    )
    def get(self, request):
        return Response(
            {
                "status": "ok",
                "service": "jarjar-api",
            }
        )


class ReadinessCheckAPIView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        responses={200: ReadinessCheckSerializer, 503: ReadinessCheckSerializer},
    )
    def get(self, request):
        database_ok = self.check_database()
        redis_ok = redis_ping()

        ready = database_ok and redis_ok

        return Response(
            {
                "status": "ok" if ready else "not_ready",
                "database": database_ok,
                "redis": redis_ok,
            },
            status=status.HTTP_200_OK if ready else status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    def check_database(self) -> bool:
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
            return True
        except Exception:
            return False    