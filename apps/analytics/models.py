from django.conf import settings
from django.db import models

from apps.common.models import BaseModel


class EventLogType(models.TextChoices):
    USER_LOGIN = "user_login", "User login"
    OTP_REQUESTED = "otp_requested", "OTP requested"
    OTP_VERIFIED = "otp_verified", "OTP verified"
    GOOGLE_LOGIN = "google_login", "Google login"

    VENDOR_CREATED = "vendor_created", "Vendor created"
    VENDOR_UPDATED = "vendor_updated", "Vendor updated"
    VENDOR_VIEWED = "vendor_viewed", "Vendor viewed"

    WHATSAPP_CLICK = "whatsapp_click", "WhatsApp click"
    LEAD_CREATED = "lead_created", "Lead created"
    LEAD_STATUS_CHANGED = "lead_status_changed", "Lead status changed"

    FAVORITE_ADDED = "favorite_added", "Favorite added"
    FAVORITE_REMOVED = "favorite_removed", "Favorite removed"

    REVIEW_CREATED = "review_created", "Review created"

    MEDIA_UPLOADED = "media_uploaded", "Media uploaded"

    SYSTEM = "system", "System"


class EventLog(BaseModel):
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="event_logs",
    )
    event_type = models.CharField(
        max_length=60,
        choices=EventLogType.choices,
        db_index=True,
    )

    entity_type = models.CharField(
        max_length=100,
        blank=True,
        db_index=True,
    )
    entity_id = models.CharField(
        max_length=100,
        blank=True,
        db_index=True,
    )

    user_ip = models.GenericIPAddressField(
        null=True,
        blank=True,
    )
    user_agent = models.TextField(
        blank=True,
    )
    path = models.CharField(
        max_length=500,
        blank=True,
    )
    method = models.CharField(
        max_length=20,
        blank=True,
    )

    metadata = models.JSONField(
        default=dict,
        blank=True,
    )

    class Meta:
        db_table = "event_logs"
        ordering = ("-created_at",)
        indexes = [
            models.Index(fields=["actor", "created_at"]),
            models.Index(fields=["event_type", "created_at"]),
            models.Index(fields=["entity_type", "entity_id"]),
        ]

    def __str__(self) -> str:
        return f"{self.event_type} - {self.created_at}"