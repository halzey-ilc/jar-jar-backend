import django_filters

from apps.analytics.models import EventLog


class EventLogFilter(django_filters.FilterSet):
    created_from = django_filters.DateTimeFilter(
        field_name="created_at",
        lookup_expr="gte",
    )
    created_to = django_filters.DateTimeFilter(
        field_name="created_at",
        lookup_expr="lte",
    )

    class Meta:
        model = EventLog
        fields = (
            "event_type",
            "entity_type",
            "entity_id",
            "actor",
            "created_from",
            "created_to",
        )