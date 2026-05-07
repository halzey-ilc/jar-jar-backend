import django_filters

from apps.planner.models import BudgetItem, ChecklistItem, EventPlan, Guest, TimelineItem


class EventPlanFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(
        field_name="status",
        lookup_expr="exact",
    )
    city = django_filters.CharFilter(
        field_name="city__slug",
        lookup_expr="iexact",
    )
    category = django_filters.CharFilter(
        field_name="category__slug",
        lookup_expr="iexact",
    )
    event_date_from = django_filters.DateFilter(
        field_name="event_date",
        lookup_expr="gte",
    )
    event_date_to = django_filters.DateFilter(
        field_name="event_date",
        lookup_expr="lte",
    )

    class Meta:
        model = EventPlan
        fields = (
            "status",
            "city",
            "category",
            "event_date_from",
            "event_date_to",
        )


class ChecklistItemFilter(django_filters.FilterSet):
    class Meta:
        model = ChecklistItem
        fields = {
            "is_completed": ["exact"],
            "due_date": ["exact", "gte", "lte"],
        }


class BudgetItemFilter(django_filters.FilterSet):
    class Meta:
        model = BudgetItem
        fields = {
            "is_paid": ["exact"],
            "amount": ["gte", "lte"],
        }


class GuestFilter(django_filters.FilterSet):
    class Meta:
        model = Guest
        fields = {
            "status": ["exact"],
            "group_name": ["exact", "icontains"],
        }


class TimelineItemFilter(django_filters.FilterSet):
    class Meta:
        model = TimelineItem
        fields = {
            "starts_at": ["gte", "lte"],
        }