import django_filters

from apps.catalog.models import Category, City


class CityFilter(django_filters.FilterSet):
    class Meta:
        model = City
        fields = {
            "slug": ["exact"],
            "is_active": ["exact"],
        }


class CategoryFilter(django_filters.FilterSet):
    class Meta:
        model = Category
        fields = {
            "slug": ["exact"],
            "is_active": ["exact"],
        }