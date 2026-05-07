from rest_framework.generics import GenericAPIView, ListAPIView
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from apps.analytics.filters import EventLogFilter
from apps.analytics.selectors import admin_analytics_summary, event_log_admin_list
from apps.analytics.serializers import AdminAnalyticsSummarySerializer, EventLogSerializer


class EventLogAdminListAPIView(ListAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = EventLogSerializer
    filterset_class = EventLogFilter
    search_fields = (
        "event_type",
        "entity_type",
        "entity_id",
        "actor__phone",
        "actor__email",
        "actor__full_name",
        "path",
    )
    ordering_fields = (
        "created_at",
        "event_type",
    )
    ordering = (
        "-created_at",
    )

    def get_queryset(self):
        return event_log_admin_list()


class AdminAnalyticsSummaryAPIView(GenericAPIView):
    permission_classes = [IsAdminUser]

    def get(self, request, *args, **kwargs):
        data = admin_analytics_summary()
        serializer = AdminAnalyticsSummarySerializer(data)
        return Response(serializer.data)