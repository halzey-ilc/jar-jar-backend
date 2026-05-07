from django.urls import path

from apps.favorites.views import FavoriteDeleteAPIView, FavoriteListCreateAPIView


urlpatterns = [
    path("", FavoriteListCreateAPIView.as_view(), name="favorite-list-create"),
    path("<uuid:vendor_id>/", FavoriteDeleteAPIView.as_view(), name="favorite-delete"),
]