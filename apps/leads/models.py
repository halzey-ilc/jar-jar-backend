from django.conf import settings
from django.db import models

from apps.common.models import BaseModel
from apps.common.validators import normalize_phone, validate_kyrgyz_phone
from apps.vendors.models import Vendor


class LeadStatus(models.TextChoices):
    NEW = "new", "New"
    IN_PROGRESS = "in_progress", "In progress"
    COMPLETED = "completed", "Completed"
    CANCELLED = "cancelled", "Cancelled"
    SPAM = "spam", "Spam"


class LeadSource(models.TextChoices):
    WHATSAPP_CLICK = "whatsapp_click", "WhatsApp click"
    MANUAL = "manual", "Manual"
    ADMIN = "admin", "Admin"


class Lead(BaseModel):
    vendor = models.ForeignKey(
        Vendor,
        on_delete=models.CASCADE,
        related_name="leads",
    )
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="leads",
    )

    client_name = models.CharField(
        max_length=255,
        blank=True,
    )
    client_phone = models.CharField(
        max_length=20,
        blank=True,
        db_index=True,
    )

    event_date = models.DateField(
        null=True,
        blank=True,
        db_index=True,
    )
    guests_count = models.PositiveIntegerField(
        null=True,
        blank=True,
    )
    message = models.TextField(
        blank=True,
    )

    source = models.CharField(
        max_length=30,
        choices=LeadSource.choices,
        default=LeadSource.WHATSAPP_CLICK,
        db_index=True,
    )
    status = models.CharField(
        max_length=30,
        choices=LeadStatus.choices,
        default=LeadStatus.NEW,
        db_index=True,
    )

    whatsapp_redirect_url = models.URLField(
        max_length=1000,
        blank=True,
    )

    user_ip = models.GenericIPAddressField(
        null=True,
        blank=True,
    )
    user_agent = models.TextField(
        blank=True,
    )
    metadata = models.JSONField(
        default=dict,
        blank=True,
    )

    class Meta:
        db_table = "leads"
        ordering = ("-created_at",)
        indexes = [
            models.Index(fields=["vendor", "status"]),
            models.Index(fields=["client", "status"]),
            models.Index(fields=["source", "created_at"]),
            models.Index(fields=["vendor", "created_at"]),
        ]

    def __str__(self) -> str:
        return f"{self.vendor.business_name} - {self.client_name or self.client_phone or self.id}"

    def clean(self) -> None:
        super().clean()

        if self.client_phone:
            self.client_phone = normalize_phone(self.client_phone)
            validate_kyrgyz_phone(self.client_phone)