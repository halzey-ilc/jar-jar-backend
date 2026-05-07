from django.contrib import admin

from apps.reviews.models import Review
from apps.reviews.services import recalculate_vendor_review_stats


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "vendor",
        "user",
        "rating",
        "status",
        "created_at",
    )
    list_filter = (
        "status",
        "rating",
        "created_at",
        "vendor__city",
        "vendor__category",
    )
    search_fields = (
        "vendor__business_name",
        "user__phone",
        "user__email",
        "user__full_name",
        "comment",
    )
    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
    )
    autocomplete_fields = (
        "vendor",
        "user",
    )

    def save_model(self, request, obj, form, change):
        old_vendor = None

        if change:
            old_obj = Review.objects.filter(id=obj.id).select_related("vendor").first()
            old_vendor = old_obj.vendor if old_obj else None

        super().save_model(request, obj, form, change)

        recalculate_vendor_review_stats(vendor=obj.vendor)

        if old_vendor and old_vendor.id != obj.vendor.id:
            recalculate_vendor_review_stats(vendor=old_vendor)

    def delete_model(self, request, obj):
        vendor = obj.vendor
        super().delete_model(request, obj)
        recalculate_vendor_review_stats(vendor=vendor)

    def delete_queryset(self, request, queryset):
        vendors = list({review.vendor for review in queryset.select_related("vendor")})
        super().delete_queryset(request, queryset)

        for vendor in vendors:
            recalculate_vendor_review_stats(vendor=vendor)