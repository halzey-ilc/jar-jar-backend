from django.contrib import admin

from apps.vendors.models import Vendor, VendorService


class VendorServiceInline(admin.TabularInline):
    model = VendorService
    extra = 0
    fields = (
        "title",
        "description",
        "price_from",
        "price_to",
        "is_active",
    )


@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "business_name",
        "owner",
        "category",
        "city",
        "status",
        "is_featured",
        "rating_avg",
        "reviews_count",
        "leads_count",
        "created_at",
    )
    list_filter = (
        "status",
        "is_featured",
        "city",
        "category",
        "created_at",
    )
    search_fields = (
        "business_name",
        "slug",
        "description",
        "owner__phone",
        "owner__email",
        "whatsapp_phone",
    )
    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
        "rating_avg",
        "reviews_count",
        "leads_count",
    )
    prepopulated_fields = {
        "slug": ("business_name",),
    }
    autocomplete_fields = (
        "owner",
        "category",
        "city",
    )
    inlines = [
        VendorServiceInline,
    ]


@admin.register(VendorService)
class VendorServiceAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "vendor",
        "title",
        "price_from",
        "price_to",
        "is_active",
        "created_at",
    )
    list_filter = (
        "is_active",
        "created_at",
    )
    search_fields = (
        "vendor__business_name",
        "title",
        "description",
    )
    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
    )
    autocomplete_fields = (
        "vendor",
    )