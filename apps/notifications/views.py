from django.core.exceptions import ObjectDoesNotExist
from rest_framework import status
from rest_framework.exceptions import NotFound
from rest_framework.generics import GenericAPIView, ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.notifications.filters import NotificationFilter
from apps.notifications.selectors import (
    notification_user_get,
    notification_user_list,
    notification_user_unread_count,
)
from apps.notifications.serializers import NotificationSerializer, NotificationUnreadCountSerializer
from apps.notifications.services import (
    mark_all_notifications_as_read,
    mark_notification_as_read,
)


class NotificationListAPIView(ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = NotificationSerializer
    filterset_class = NotificationFilter
    search_fields = (
        "title",
        "body",
    )
    ordering_fields = (
        "created_at",
        "read_at",
    )
    ordering = (
        "-created_at",
    )

    def get_queryset(self):
        return notification_user_list(self.request.user)


class NotificationUnreadCountAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        serializer = NotificationUnreadCountSerializer(
            {
                "unread_count": notification_user_unread_count(request.user),
            }
        )
        return Response(serializer.data, status=status.HTTP_200_OK)


class NotificationReadAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get_object(self):
        try:
            return notification_user_get(
                user=self.request.user,
                notification_id=self.kwargs["notification_id"],
            )
        except ObjectDoesNotExist as exc:
            raise NotFound("Notification not found.") from exc

    def patch(self, request, *args, **kwargs):
        notification = self.get_object()
        notification = mark_notification_as_read(notification=notification)
        serializer = NotificationSerializer(notification)
        return Response(serializer.data, status=status.HTTP_200_OK)


class NotificationReadAllAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        count = mark_all_notifications_as_read(user=request.user)
        return Response(
            {
                "updated": count,
            },
            status=status.HTTP_200_OK,
        )