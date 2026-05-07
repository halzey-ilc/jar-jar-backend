from django.contrib import admin

from apps.leads.models import Lead


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "vendor",
        "client",
        "client_name",
        "client_phone",
        "event_date",
        "guests_count",
        "source",
        "status",
        "created_at",
    )
    list_filter = (
        "status",
        "source",
        "event_date",
        "created_at",
        "vendor__city",
        "vendor__category",
    )
    search_fields = (
        "vendor__business_name",
        "client__phone",
        "client__email",
        "client_name",
        "client_phone",
        "message",
    )
    readonly_fields = (
        "id",
        "vendor",
        "client",
        "source",
        "whatsapp_redirect_url",
        "user_ip",
        "user_agent",
        "metadata",
        "created_at",
        "updated_at",
    )
    autocomplete_fields = (
        "vendor",
        "client",
    )