from django.urls import path

from apps.common.views import HealthCheckAPIView, ReadinessCheckAPIView


urlpatterns = [
    path("health/", HealthCheckAPIView.as_view(), name="health-check"),
    path("ready/", ReadinessCheckAPIView.as_view(), name="readiness-check"),
]