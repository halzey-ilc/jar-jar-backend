from django.contrib import admin

from apps.analytics.models import EventLog


@admin.register(EventLog)
class EventLogAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "event_type",
        "actor",
        "entity_type",
        "entity_id",
        "user_ip",
        "method",
        "path",
        "created_at",
    )
    list_filter = (
        "event_type",
        "entity_type",
        "created_at",
    )
    search_fields = (
        "actor__phone",
        "actor__email",
        "actor__full_name",
        "event_type",
        "entity_type",
        "entity_id",
        "path",
        "user_ip",
    )
    readonly_fields = (
        "id",
        "actor",
        "event_type",
        "entity_type",
        "entity_id",
        "user_ip",
        "user_agent",
        "path",
        "method",
        "metadata",
        "created_at",
        "updated_at",
    )