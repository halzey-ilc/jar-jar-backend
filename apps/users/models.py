from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from apps.common.models import BaseModel
from apps.common.validators import normalize_phone, validate_kyrgyz_phone


class UserRole(models.TextChoices):
    CLIENT = "client", "Client"
    VENDOR = "vendor", "Vendor"
    ADMIN = "admin", "Admin"


class UserManager(BaseUserManager):
    def create_user(
        self,
        phone: str | None = None,
        email: str | None = None,
        password: str | None = None,
        **extra_fields,
    ):
        if phone:
            phone = normalize_phone(phone)
            validate_kyrgyz_phone(phone)

        if email:
            email = self.normalize_email(email).lower()

        if not phone and not email:
            raise ValueError("User must have phone or email.")

        user = self.model(
            phone=phone,
            email=email,
            **extra_fields,
        )

        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()

        user.full_clean()
        user.save(using=self._db)
        return user

    def create_superuser(
        self,
        phone: str,
        password: str | None = None,
        **extra_fields,
    ):
        extra_fields.setdefault("role", UserRole.ADMIN)
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("is_phone_verified", True)

        if not phone:
            raise ValueError("Superuser must have phone.")

        if not password:
            raise ValueError("Superuser must have password.")

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")

        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(
            phone=phone,
            password=password,
            **extra_fields,
        )


class User(AbstractBaseUser, PermissionsMixin, BaseModel):
    phone = models.CharField(
        max_length=20,
        unique=True,
        null=True,
        blank=True,
        db_index=True,
    )
    email = models.EmailField(
        unique=True,
        null=True,
        blank=True,
        db_index=True,
    )

    full_name = models.CharField(
        max_length=255,
        blank=True,
    )
    avatar = models.ImageField(
        upload_to="users/avatars/%Y/%m/%d/",
        null=True,
        blank=True,
    )
    avatar_url = models.URLField(
        blank=True,
    )

    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.CLIENT,
        db_index=True,
    )

    is_phone_verified = models.BooleanField(
        default=False,
        db_index=True,
    )
    is_email_verified = models.BooleanField(
        default=False,
        db_index=True,
    )

    is_active = models.BooleanField(
        default=True,
        db_index=True,
    )
    is_staff = models.BooleanField(
        default=False,
        db_index=True,
    )

    last_login_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    objects = UserManager()

    USERNAME_FIELD = "phone"
    REQUIRED_FIELDS = []

    class Meta:
        db_table = "users"
        ordering = ("-created_at",)
        indexes = [
            models.Index(fields=["role", "is_active"]),
            models.Index(fields=["phone", "is_phone_verified"]),
            models.Index(fields=["email", "is_email_verified"]),
        ]

    def __str__(self) -> str:
        return self.full_name or self.phone or self.email or str(self.id)

    def clean(self) -> None:
        super().clean()

        if self.phone:
            self.phone = normalize_phone(self.phone)
            validate_kyrgyz_phone(self.phone)

        if self.email:
            self.email = self.email.lower()

        if not self.phone and not self.email:
            raise ValidationError("User must have phone or email.")

    @property
    def is_client(self) -> bool:
        return self.role == UserRole.CLIENT

    @property
    def is_vendor(self) -> bool:
        return self.role == UserRole.VENDOR

    @property
    def is_admin_role(self) -> bool:
        return self.role == UserRole.ADMIN

    def mark_phone_verified(self) -> None:
        self.is_phone_verified = True
        self.last_login_at = timezone.now()
        self.save(
            update_fields=[
                "is_phone_verified",
                "last_login_at",
                "updated_at",
            ]
        )

    def mark_email_verified(self) -> None:
        self.is_email_verified = True
        self.save(
            update_fields=[
                "is_email_verified",
                "updated_at",
            ]
        )