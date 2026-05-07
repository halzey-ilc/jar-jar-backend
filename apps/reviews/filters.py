import django_filters

from apps.reviews.models import Review


class ReviewFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(
        field_name="status",
        lookup_expr="exact",
    )
    rating = django_filters.NumberFilter(
        field_name="rating",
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

    class Meta:
        model = Review
        fields = (
            "status",
            "rating",
            "created_from",
            "created_to",
        )