from django.urls import path

from apps.notifications.views import (
    NotificationListAPIView,
    NotificationReadAPIView,
    NotificationReadAllAPIView,
    NotificationUnreadCountAPIView,
)


urlpatterns = [
    path("", NotificationListAPIView.as_view(), name="notification-list"),
    path("unread-count/", NotificationUnreadCountAPIView.as_view(), name="notification-unread-count"),
    path("read-all/", NotificationReadAllAPIView.as_view(), name="notification-read-all"),
    path("<uuid:notification_id>/read/", NotificationReadAPIView.as_view(), name="notification-read"),
]