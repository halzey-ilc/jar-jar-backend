from django.contrib import admin

from apps.favorites.models import Favorite


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "vendor",
        "created_at",
    )
    list_filter = (
        "created_at",
        "vendor__city",
        "vendor__category",
    )
    search_fields = (
        "user__phone",
        "user__email",
        "vendor__business_name",
    )
    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
    )
    autocomplete_fields = (
        "user",
        "vendor",
    )