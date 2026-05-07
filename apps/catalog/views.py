from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.permissions import AllowAny

from apps.catalog.models import Category, City
from apps.catalog.serializers import CategorySerializer, CitySerializer
from apps.catalog.selectors import category_list, city_list


class CityListAPIView(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = CitySerializer
    filterset_fields = (
        "slug",
    )
    search_fields = (
        "name",
    )
    ordering_fields = (
        "ordering",
        "name",
    )

    def get_queryset(self):
        return city_list()


class CityDetailAPIView(RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = CitySerializer
    lookup_field = "slug"

    def get_queryset(self):
        return city_list()


class CategoryListAPIView(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = CategorySerializer
    filterset_fields = (
        "slug",
    )
    search_fields = (
        "name",
        "description",
    )
    ordering_fields = (
        "ordering",
        "name",
    )

    def get_queryset(self):
        return category_list()


class CategoryDetailAPIView(RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = CategorySerializer
    lookup_field = "slug"

    def get_queryset(self):
        return category_list()