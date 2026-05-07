from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.common.models import BaseModel


class NotificationType(models.TextChoices):
    SYSTEM = "system", "System"
    LEAD_CREATED = "lead_created", "Lead created"
    LEAD_STATUS_CHANGED = "lead_status_changed", "Lead status changed"
    REVIEW_CREATED = "review_created", "Review created"
    REVIEW_APPROVED = "review_approved", "Review approved"
    VENDOR_APPROVED = "vendor_approved", "Vendor approved"
    VENDOR_REJECTED = "vendor_rejected", "Vendor rejected"


class NotificationChannel(models.TextChoices):
    IN_APP = "in_app", "In app"
    SMS = "sms", "SMS"
    EMAIL = "email", "Email"
    PUSH = "push", "Push"


class NotificationStatus(models.TextChoices):
    CREATED = "created", "Created"
    SENT = "sent", "Sent"
    FAILED = "failed", "Failed"


class Notification(BaseModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    type = models.CharField(
        max_length=40,
        choices=NotificationType.choices,
        default=NotificationType.SYSTEM,
        db_index=True,
    )
    channel = models.CharField(
        max_length=20,
        choices=NotificationChannel.choices,
        default=NotificationChannel.IN_APP,
        db_index=True,
    )
    status = models.CharField(
        max_length=20,
        choices=NotificationStatus.choices,
        default=NotificationStatus.CREATED,
        db_index=True,
    )

    title = models.CharField(
        max_length=255,
    )
    body = models.TextField(
        blank=True,
    )
    action_url = models.CharField(
        max_length=500,
        blank=True,
    )
    data = models.JSONField(
        default=dict,
        blank=True,
    )

    read_at = models.DateTimeField(
        null=True,
        blank=True,
        db_index=True,
    )

    class Meta:
        db_table = "notifications"
        ordering = ("-created_at",)
        indexes = [
            models.Index(fields=["user", "read_at"]),
            models.Index(fields=["user", "created_at"]),
            models.Index(fields=["type", "created_at"]),
            models.Index(fields=["status", "channel"]),
        ]

    def __str__(self) -> str:
        return f"{self.user_id} - {self.title}"

    @property
    def is_read(self) -> bool:
        return self.read_at is not None

    def mark_as_read(self) -> None:
        if self.read_at:
            return

        self.read_at = timezone.now()
        self.save(update_fields=["read_at", "updated_at"])