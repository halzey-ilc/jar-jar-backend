from django.urls import path

from apps.analytics.views import AdminAnalyticsSummaryAPIView, EventLogAdminListAPIView


urlpatterns = [
    path("summary/", AdminAnalyticsSummaryAPIView.as_view(), name="admin-analytics-summary"),
    path("events/", EventLogAdminListAPIView.as_view(), name="event-log-admin-list"),
]