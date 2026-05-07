from django.contrib import admin

from apps.planner.models import BudgetItem, ChecklistItem, EventPlan, Guest, TimelineItem


class ChecklistItemInline(admin.TabularInline):
    model = ChecklistItem
    extra = 0
    fields = (
        "title",
        "is_completed",
        "due_date",
        "ordering",
    )


class BudgetItemInline(admin.TabularInline):
    model = BudgetItem
    extra = 0
    fields = (
        "title",
        "amount",
        "is_paid",
    )


class GuestInline(admin.TabularInline):
    model = Guest
    extra = 0
    fields = (
        "full_name",
        "phone",
        "group_name",
        "status",
        "plus_ones",
    )


class TimelineItemInline(admin.TabularInline):
    model = TimelineItem
    extra = 0
    fields = (
        "title",
        "starts_at",
        "ends_at",
        "location",
        "ordering",
    )


@admin.register(EventPlan)
class EventPlanAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "owner",
        "city",
        "category",
        "event_date",
        "guests_expected",
        "budget_total",
        "budget_paid",
        "status",
        "created_at",
    )
    list_filter = (
        "status",
        "city",
        "category",
        "event_date",
        "created_at",
    )
    search_fields = (
        "title",
        "event_type",
        "owner__phone",
        "owner__email",
        "owner__full_name",
        "notes",
    )
    readonly_fields = (
        "id",
        "budget_total",
        "budget_paid",
        "created_at",
        "updated_at",
    )
    autocomplete_fields = (
        "owner",
        "city",
        "category",
    )
    inlines = [
        ChecklistItemInline,
        BudgetItemInline,
        GuestInline,
        TimelineItemInline,
    ]


@admin.register(ChecklistItem)
class ChecklistItemAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "plan",
        "title",
        "is_completed",
        "due_date",
        "ordering",
        "created_at",
    )
    list_filter = (
        "is_completed",
        "due_date",
        "created_at",
    )
    search_fields = (
        "plan__title",
        "title",
        "description",
    )
    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
    )
    autocomplete_fields = (
        "plan",
    )


@admin.register(BudgetItem)
class BudgetItemAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "plan",
        "title",
        "amount",
        "is_paid",
        "created_at",
    )
    list_filter = (
        "is_paid",
        "created_at",
    )
    search_fields = (
        "plan__title",
        "title",
        "notes",
    )
    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
    )
    autocomplete_fields = (
        "plan",
    )


@admin.register(Guest)
class GuestAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "plan",
        "full_name",
        "phone",
        "group_name",
        "status",
        "plus_ones",
        "created_at",
    )
    list_filter = (
        "status",
        "group_name",
        "created_at",
    )
    search_fields = (
        "plan__title",
        "full_name",
        "phone",
        "group_name",
        "notes",
    )
    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
    )
    autocomplete_fields = (
        "plan",
    )


@admin.register(TimelineItem)
class TimelineItemAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "plan",
        "title",
        "starts_at",
        "ends_at",
        "location",
        "ordering",
        "created_at",
    )
    list_filter = (
        "starts_at",
        "created_at",
    )
    search_fields = (
        "plan__title",
        "title",
        "description",
        "location",
    )
    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
    )
    autocomplete_fields = (
        "plan",
    )