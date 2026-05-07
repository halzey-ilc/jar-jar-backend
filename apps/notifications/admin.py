from django.contrib import admin

from apps.notifications.models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "type",
        "channel",
        "status",
        "title",
        "read_at",
        "created_at",
    )
    list_filter = (
        "type",
        "channel",
        "status",
        "read_at",
        "created_at",
    )
    search_fields = (
        "user__phone",
        "user__email",
        "user__full_name",
        "title",
        "body",
    )
    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
    )
    autocomplete_fields = (
        "user",
    )