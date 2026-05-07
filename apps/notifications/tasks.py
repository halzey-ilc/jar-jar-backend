from celery import shared_task

from apps.notifications.models import Notification, NotificationStatus


@shared_task(
    name="notifications.dispatch_notification",
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def dispatch_notification_task(notification_id: str) -> bool:
    notification = Notification.objects.get(id=notification_id)

    if notification.channel == "in_app":
        notification.status = NotificationStatus.SENT
        notification.save(update_fields=["status", "updated_at"])
        return True

    notification.status = NotificationStatus.CREATED
    notification.save(update_fields=["status", "updated_at"])

    return True