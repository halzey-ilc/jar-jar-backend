from rest_framework import serializers

from apps.catalog.models import Category, City
from apps.catalog.serializers import CategorySerializer, CitySerializer
from apps.planner.models import BudgetItem, ChecklistItem, EventPlan, Guest, TimelineItem


class ChecklistItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChecklistItem
        fields = (
            "id",
            "title",
            "description",
            "is_completed",
            "due_date",
            "ordering",
            "created_at",
            "updated_at",
        )


class BudgetItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = BudgetItem
        fields = (
            "id",
            "title",
            "amount",
            "is_paid",
            "notes",
            "created_at",
            "updated_at",
        )


class GuestSerializer(serializers.ModelSerializer):
    class Meta:
        model = Guest
        fields = (
            "id",
            "full_name",
            "phone",
            "group_name",
            "status",
            "plus_ones",
            "notes",
            "created_at",
            "updated_at",
        )


class TimelineItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = TimelineItem
        fields = (
            "id",
            "title",
            "description",
            "starts_at",
            "ends_at",
            "location",
            "ordering",
            "created_at",
            "updated_at",
        )


class EventPlanListSerializer(serializers.ModelSerializer):
    city = CitySerializer(read_only=True)
    category = CategorySerializer(read_only=True)

    class Meta:
        model = EventPlan
        fields = (
            "id",
            "title",
            "event_type",
            "category",
            "city",
            "event_date",
            "guests_expected",
            "budget_total",
            "budget_paid",
            "status",
            "created_at",
            "updated_at",
        )


class EventPlanDetailSerializer(serializers.ModelSerializer):
    city = CitySerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    checklist_items = ChecklistItemSerializer(many=True, read_only=True)
    budget_items = BudgetItemSerializer(many=True, read_only=True)
    guests = GuestSerializer(many=True, read_only=True)
    timeline_items = TimelineItemSerializer(many=True, read_only=True)

    class Meta:
        model = EventPlan
        fields = (
            "id",
            "title",
            "event_type",
            "category",
            "city",
            "event_date",
            "guests_expected",
            "budget_total",
            "budget_paid",
            "notes",
            "status",
            "checklist_items",
            "budget_items",
            "guests",
            "timeline_items",
            "created_at",
            "updated_at",
        )


class EventPlanCreateUpdateSerializer(serializers.ModelSerializer):
    category = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.filter(is_active=True),
        required=False,
        allow_null=True,
    )
    city = serializers.PrimaryKeyRelatedField(
        queryset=City.objects.filter(is_active=True),
        required=False,
        allow_null=True,
    )

    class Meta:
        model = EventPlan
        fields = (
            "title",
            "event_type",
            "category",
            "city",
            "event_date",
            "guests_expected",
            "notes",
            "status",
        )


class ChecklistItemCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChecklistItem
        fields = (
            "title",
            "description",
            "is_completed",
            "due_date",
            "ordering",
        )


class BudgetItemCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = BudgetItem
        fields = (
            "title",
            "amount",
            "is_paid",
            "notes",
        )


class GuestCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Guest
        fields = (
            "full_name",
            "phone",
            "group_name",
            "status",
            "plus_ones",
            "notes",
        )


class TimelineItemCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = TimelineItem
        fields = (
            "title",
            "description",
            "starts_at",
            "ends_at",
            "location",
            "ordering",
        )