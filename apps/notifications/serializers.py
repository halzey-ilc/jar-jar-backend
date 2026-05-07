from rest_framework import serializers

from apps.notifications.models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    is_read = serializers.BooleanField(read_only=True)

    class Meta:
        model = Notification
        fields = (
            "id",
            "type",
            "channel",
            "status",
            "title",
            "body",
            "action_url",
            "data",
            "read_at",
            "is_read",
            "created_at",
            "updated_at",
        )


class NotificationUnreadCountSerializer(serializers.Serializer):
    unread_count = serializers.IntegerField()