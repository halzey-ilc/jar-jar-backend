from django.db.models import QuerySet

from apps.notifications.models import Notification


def notification_user_list(user) -> QuerySet[Notification]:
    return Notification.objects.filter(user=user).order_by("-created_at")


def notification_user_unread_list(user) -> QuerySet[Notification]:
    return notification_user_list(user).filter(read_at__isnull=True)


def notification_user_unread_count(user) -> int:
    return notification_user_unread_list(user).count()


def notification_user_get(user, notification_id: str) -> Notification:
    return notification_user_list(user).get(id=notification_id)