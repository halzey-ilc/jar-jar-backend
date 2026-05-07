from django.conf import settings
from django.db import models

from apps.common.models import BaseModel
from apps.vendors.models import Vendor


class MediaFileType(models.TextChoices):
    IMAGE = "image", "Image"
    VIDEO = "video", "Video"
    DOCUMENT = "document", "Document"
    OTHER = "other", "Other"


class MediaFilePurpose(models.TextChoices):
    VENDOR_GALLERY = "vendor_gallery", "Vendor gallery"
    VENDOR_LOGO = "vendor_logo", "Vendor logo"
    VENDOR_COVER = "vendor_cover", "Vendor cover"
    REVIEW_ATTACHMENT = "review_attachment", "Review attachment"
    OTHER = "other", "Other"


class MediaFileStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    APPROVED = "approved", "Approved"
    REJECTED = "rejected", "Rejected"
    HIDDEN = "hidden", "Hidden"


class MediaFile(BaseModel):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="media_files",
    )
    vendor = models.ForeignKey(
        Vendor,
        on_delete=models.CASCADE,
        related_name="media_files",
        null=True,
        blank=True,
    )

    file = models.FileField(
        upload_to="mediafiles/%Y/%m/%d/",
    )
    original_name = models.CharField(
        max_length=255,
        blank=True,
    )
    mime_type = models.CharField(
        max_length=120,
        blank=True,
    )
    size_bytes = models.PositiveIntegerField(
        default=0,
    )

    file_type = models.CharField(
        max_length=20,
        choices=MediaFileType.choices,
        default=MediaFileType.OTHER,
        db_index=True,
    )
    purpose = models.CharField(
        max_length=40,
        choices=MediaFilePurpose.choices,
        default=MediaFilePurpose.OTHER,
        db_index=True,
    )
    status = models.CharField(
        max_length=20,
        choices=MediaFileStatus.choices,
        default=MediaFileStatus.PENDING,
        db_index=True,
    )

    width = models.PositiveIntegerField(
        null=True,
        blank=True,
    )
    height = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    alt_text = models.CharField(
        max_length=255,
        blank=True,
    )
    ordering = models.PositiveIntegerField(
        default=0,
        db_index=True,
    )
    is_public = models.BooleanField(
        default=True,
        db_index=True,
    )
    rejection_reason = models.TextField(
        blank=True,
    )

    class Meta:
        db_table = "media_files"
        ordering = ("ordering", "-created_at")
        indexes = [
            models.Index(fields=["owner", "created_at"]),
            models.Index(fields=["vendor", "status", "purpose"]),
            models.Index(fields=["status", "is_public"]),
            models.Index(fields=["file_type", "purpose"]),
        ]

    def __str__(self) -> str:
        return self.original_name or str(self.id)