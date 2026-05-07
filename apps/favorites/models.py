from django.conf import settings
from django.db import models

from apps.common.models import BaseModel
from apps.vendors.models import Vendor


class Favorite(BaseModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="favorites",
    )
    vendor = models.ForeignKey(
        Vendor,
        on_delete=models.CASCADE,
        related_name="favorites",
    )

    class Meta:
        db_table = "favorites"
        ordering = ("-created_at",)
        constraints = [
            models.UniqueConstraint(
                fields=["user", "vendor"],
                name="unique_user_vendor_favorite",
            ),
        ]
        indexes = [
            models.Index(fields=["user", "created_at"]),
            models.Index(fields=["vendor", "created_at"]),
        ]

    def __str__(self) -> str:
        return f"{self.user_id} -> {self.vendor.business_name}"