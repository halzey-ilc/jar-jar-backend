from django.contrib import admin

from apps.mediafiles.models import MediaFile


@admin.register(MediaFile)
class MediaFileAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "owner",
        "vendor",
        "original_name",
        "file_type",
        "purpose",
        "status",
        "is_public",
        "ordering",
        "created_at",
    )
    list_filter = (
        "file_type",
        "purpose",
        "status",
        "is_public",
        "created_at",
        "vendor__city",
        "vendor__category",
    )
    search_fields = (
        "owner__phone",
        "owner__email",
        "vendor__business_name",
        "original_name",
        "alt_text",
    )
    readonly_fields = (
        "id",
        "original_name",
        "mime_type",
        "size_bytes",
        "file_type",
        "width",
        "height",
        "created_at",
        "updated_at",
    )
    autocomplete_fields = (
        "owner",
        "vendor",
    )