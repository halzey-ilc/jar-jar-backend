from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from apps.users.models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    model = User

    list_display = (
        "id",
        "phone",
        "email",
        "full_name",
        "role",
        "is_phone_verified",
        "is_email_verified",
        "is_active",
        "is_staff",
        "created_at",
    )
    list_filter = (
        "role",
        "is_phone_verified",
        "is_email_verified",
        "is_active",
        "is_staff",
        "created_at",
    )
    search_fields = (
        "phone",
        "email",
        "full_name",
    )
    ordering = ("-created_at",)

    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
        "last_login",
        "last_login_at",
    )

    fieldsets = (
        (
            "Account",
            {
                "fields": (
                    "id",
                    "phone",
                    "email",
                    "password",
                )
            },
        ),
        (
            "Profile",
            {
                "fields": (
                    "full_name",
                    "avatar",
                    "avatar_url",
                )
            },
        ),
        (
            "Role and verification",
            {
                "fields": (
                    "role",
                    "is_phone_verified",
                    "is_email_verified",
                )
            },
        ),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        (
            "Dates",
            {
                "fields": (
                    "last_login",
                    "last_login_at",
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )

    add_fieldsets = (
        (
            "Create user",
            {
                "classes": ("wide",),
                "fields": (
                    "phone",
                    "email",
                    "full_name",
                    "role",
                    "password1",
                    "password2",
                    "is_phone_verified",
                    "is_email_verified",
                    "is_active",
                    "is_staff",
                    "is_superuser",
                ),
            },
        ),
    )