from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.common.models import BaseModel
from apps.common.validators import normalize_phone, validate_kyrgyz_phone


class SocialProvider(models.TextChoices):
    GOOGLE = "google", "Google"


class SocialAccount(BaseModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="social_accounts",
    )
    provider = models.CharField(
        max_length=50,
        choices=SocialProvider.choices,
        db_index=True,
    )
    provider_user_id = models.CharField(
        max_length=255,
        db_index=True,
    )
    email = models.EmailField(
        null=True,
        blank=True,
        db_index=True,
    )
    full_name = models.CharField(
        max_length=255,
        blank=True,
    )
    avatar_url = models.URLField(
        blank=True,
    )
    extra_data = models.JSONField(
        default=dict,
        blank=True,
    )

    class Meta:
        db_table = "social_accounts"
        ordering = ("-created_at",)
        constraints = [
            models.UniqueConstraint(
                fields=["provider", "provider_user_id"],
                name="unique_social_provider_user_id",
            ),
        ]
        indexes = [
            models.Index(fields=["provider", "email"]),
        ]

    def __str__(self) -> str:
        return f"{self.provider}:{self.email or self.provider_user_id}"


class PhoneOTPPurpose(models.TextChoices):
    LOGIN = "login", "Login"
    VERIFY_PHONE = "verify_phone", "Verify phone"


class PhoneOTP(BaseModel):
    phone = models.CharField(
        max_length=20,
        db_index=True,
    )
    purpose = models.CharField(
        max_length=30,
        choices=PhoneOTPPurpose.choices,
        default=PhoneOTPPurpose.LOGIN,
        db_index=True,
    )
    code_hash = models.CharField(
        max_length=255,
    )
    expires_at = models.DateTimeField(
        db_index=True,
    )
    attempts = models.PositiveSmallIntegerField(
        default=0,
    )
    is_used = models.BooleanField(
        default=False,
        db_index=True,
    )

    class Meta:
        db_table = "phone_otps"
        ordering = ("-created_at",)
        indexes = [
            models.Index(fields=["phone", "purpose", "is_used"]),
            models.Index(fields=["phone", "created_at"]),
        ]

    def __str__(self) -> str:
        return f"{self.phone}:{self.purpose}"

    def clean(self) -> None:
        super().clean()
        self.phone = normalize_phone(self.phone)
        validate_kyrgyz_phone(self.phone)

    @property
    def is_expired(self) -> bool:
        return timezone.now() >= self.expires_at

    @property
    def is_valid_for_check(self) -> bool:
        return not self.is_used and not self.is_expired