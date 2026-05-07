from django.urls import path

from apps.catalog.views import (
    CategoryDetailAPIView,
    CategoryListAPIView,
    CityDetailAPIView,
    CityListAPIView,
)


urlpatterns = [
    path("cities/", CityListAPIView.as_view(), name="city-list"),
    path("cities/<slug:slug>/", CityDetailAPIView.as_view(), name="city-detail"),

    path("categories/", CategoryListAPIView.as_view(), name="category-list"),
    path("categories/<slug:slug>/", CategoryDetailAPIView.as_view(), name="category-detail"),
]