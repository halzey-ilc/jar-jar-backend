import django_filters

from apps.mediafiles.models import MediaFile


class MediaFileFilter(django_filters.FilterSet):
    vendor = django_filters.UUIDFilter(
        field_name="vendor_id",
    )
    status = django_filters.CharFilter(
        field_name="status",
        lookup_expr="exact",
    )
    file_type = django_filters.CharFilter(
        field_name="file_type",
        lookup_expr="exact",
    )
    purpose = django_filters.CharFilter(
        field_name="purpose",
        lookup_expr="exact",
    )

    class Meta:
        model = MediaFile
        fields = (
            "vendor",
            "status",
            "file_type",
            "purpose",
            "is_public",
        )