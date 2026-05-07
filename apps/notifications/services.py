from django.db import transaction
from django.utils import timezone

from apps.notifications.models import (
    Notification,
    NotificationChannel,
    NotificationStatus,
    NotificationType,
)


@transaction.atomic
def create_notification(
    *,
    user,
    title: str,
    body: str = "",
    type: str = NotificationType.SYSTEM,
    channel: str = NotificationChannel.IN_APP,
    action_url: str = "",
    data: dict | None = None,
) -> Notification:
    notification = Notification.objects.create(
        user=user,
        title=title,
        body=body,
        type=type,
        channel=channel,
        action_url=action_url,
        data=data or {},
        status=NotificationStatus.CREATED,
    )

    from apps.notifications.tasks import dispatch_notification_task

    transaction.on_commit(
        lambda: dispatch_notification_task.delay(str(notification.id))
    )

    return notification


@transaction.atomic
def mark_notification_as_read(*, notification: Notification) -> Notification:
    notification.mark_as_read()
    return notification


@transaction.atomic
def mark_all_notifications_as_read(*, user) -> int:
    now = timezone.now()

    return Notification.objects.filter(
        user=user,
        read_at__isnull=True,
    ).update(
        read_at=now,
        updated_at=now,
    )