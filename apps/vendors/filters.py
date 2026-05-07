import django_filters

from apps.vendors.models import Vendor


class VendorFilter(django_filters.FilterSet):
    city = django_filters.CharFilter(
        field_name="city__slug",
        lookup_expr="iexact",
    )
    category = django_filters.CharFilter(
        field_name="category__slug",
        lookup_expr="iexact",
    )
    min_price = django_filters.NumberFilter(
        field_name="price_from",
        lookup_expr="gte",
    )
    max_price = django_filters.NumberFilter(
        field_name="price_from",
        lookup_expr="lte",
    )
    is_featured = django_filters.BooleanFilter(
        field_name="is_featured",
    )

    class Meta:
        model = Vendor
        fields = (
            "city",
            "category",
            "min_price",
            "max_price",
            "is_featured",
        )