from django.db.models import QuerySet

from apps.catalog.models import Category, City


def city_list() -> QuerySet[City]:
    return City.objects.filter(is_active=True).order_by("ordering", "name")


def category_list() -> QuerySet[Category]:
    return Category.objects.filter(is_active=True).order_by("ordering", "name")


def city_get_by_slug(slug: str) -> City:
    return city_list().get(slug=slug)


def category_get_by_slug(slug: str) -> Category:
    return category_list().get(slug=slug)