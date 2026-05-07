from django.conf import settings
from django.db import models

from apps.catalog.models import Category, City
from apps.common.models import BaseModel
from apps.common.validators import normalize_phone, validate_kyrgyz_phone


class VendorStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    PENDING_MODERATION = "pending_moderation", "Pending moderation"
    ACTIVE = "active", "Active"
    REJECTED = "rejected", "Rejected"
    BLOCKED = "blocked", "Blocked"


class Vendor(BaseModel):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="vendors",
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="vendors",
    )
    city = models.ForeignKey(
        City,
        on_delete=models.PROTECT,
        related_name="vendors",
    )

    business_name = models.CharField(
        max_length=255,
    )
    slug = models.SlugField(
        max_length=280,
        unique=True,
        allow_unicode=True,
        db_index=True,
    )
    description = models.TextField(
        blank=True,
    )

    address = models.CharField(
        max_length=255,
        blank=True,
    )
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
    )

    phone = models.CharField(
        max_length=20,
        blank=True,
    )
    whatsapp_phone = models.CharField(
        max_length=20,
        db_index=True,
    )
    email = models.EmailField(
        blank=True,
    )
    instagram_url = models.URLField(
        blank=True,
    )
    website_url = models.URLField(
        blank=True,
    )

    logo = models.ImageField(
        upload_to="vendors/logos/%Y/%m/%d/",
        null=True,
        blank=True,
    )
    cover_image = models.ImageField(
        upload_to="vendors/covers/%Y/%m/%d/",
        null=True,
        blank=True,
    )

    price_from = models.PositiveIntegerField(
        null=True,
        blank=True,
        db_index=True,
        help_text="Minimum price in KGS.",
    )

    status = models.CharField(
        max_length=30,
        choices=VendorStatus.choices,
        default=VendorStatus.PENDING_MODERATION,
        db_index=True,
    )
    rejection_reason = models.TextField(
        blank=True,
    )

    is_featured = models.BooleanField(
        default=False,
        db_index=True,
    )
    rating_avg = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0,
        db_index=True,
    )
    reviews_count = models.PositiveIntegerField(
        default=0,
    )
    leads_count = models.PositiveIntegerField(
        default=0,
    )

    class Meta:
        db_table = "vendors"
        ordering = ("-is_featured", "-rating_avg", "-created_at")
        indexes = [
            models.Index(fields=["status", "city", "category"]),
            models.Index(fields=["status", "is_featured"]),
            models.Index(fields=["city", "category", "price_from"]),
            models.Index(fields=["owner", "status"]),
        ]

    def __str__(self) -> str:
        return self.business_name

    def clean(self) -> None:
        super().clean()

        if self.phone:
            self.phone = normalize_phone(self.phone)
            validate_kyrgyz_phone(self.phone)

        if self.whatsapp_phone:
            self.whatsapp_phone = normalize_phone(self.whatsapp_phone)
            validate_kyrgyz_phone(self.whatsapp_phone)


class VendorService(BaseModel):
    vendor = models.ForeignKey(
        Vendor,
        on_delete=models.CASCADE,
        related_name="services",
    )
    title = models.CharField(
        max_length=255,
    )
    description = models.TextField(
        blank=True,
    )
    price_from = models.PositiveIntegerField(
        null=True,
        blank=True,
    )
    price_to = models.PositiveIntegerField(
        null=True,
        blank=True,
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
    )

    class Meta:
        db_table = "vendor_services"
        ordering = ("created_at",)
        indexes = [
            models.Index(fields=["vendor", "is_active"]),
        ]

    def __str__(self) -> str:
        return f"{self.vendor.business_name}: {self.title}"