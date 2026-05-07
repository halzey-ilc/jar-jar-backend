import django_filters

from apps.notifications.models import Notification


class NotificationFilter(django_filters.FilterSet):
    is_read = django_filters.BooleanFilter(method="filter_is_read")

    class Meta:
        model = Notification
        fields = {
            "type": ["exact"],
            "channel": ["exact"],
            "status": ["exact"],
            "created_at": ["gte", "lte"],
        }

    def filter_is_read(self, queryset, name, value):
        if value:
            return queryset.filter(read_at__isnull=False)

        return queryset.filter(read_at__isnull=True)