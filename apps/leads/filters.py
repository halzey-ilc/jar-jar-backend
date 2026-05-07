import django_filters

from apps.leads.models import Lead


class LeadFilter(django_filters.FilterSet):
    vendor = django_filters.UUIDFilter(
        field_name="vendor_id",
    )
    status = django_filters.CharFilter(
        field_name="status",
        lookup_expr="exact",
    )
    source = django_filters.CharFilter(
        field_name="source",
        lookup_expr="exact",
    )
    created_from = django_filters.DateTimeFilter(
        field_name="created_at",
        lookup_expr="gte",
    )
    created_to = django_filters.DateTimeFilter(
        field_name="created_at",
        lookup_expr="lte",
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
        model = Lead
        fields = (
            "vendor",
            "status",
            "source",
            "created_from",
            "created_to",
            "event_date_from",
            "event_date_to",
        )