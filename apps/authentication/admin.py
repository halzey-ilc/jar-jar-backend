from django.contrib import admin

from apps.authentication.models import PhoneOTP, SocialAccount


@admin.register(SocialAccount)
class SocialAccountAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "provider",
        "provider_user_id",
        "email",
        "created_at",
    )
    list_filter = (
        "provider",
        "created_at",
    )
    search_fields = (
        "user__phone",
        "user__email",
        "provider_user_id",
        "email",
    )
    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
    )


@admin.register(PhoneOTP)
class PhoneOTPAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "phone",
        "purpose",
        "expires_at",
        "attempts",
        "is_used",
        "created_at",
    )
    list_filter = (
        "purpose",
        "is_used",
        "created_at",
        "expires_at",
    )
    search_fields = (
        "phone",
    )
    readonly_fields = (
        "id",
        "phone",
        "purpose",
        "code_hash",
        "expires_at",
        "attempts",
        "is_used",
        "created_at",
        "updated_at",
    )