from rest_framework import serializers

from apps.favorites.models import Favorite
from apps.vendors.serializers import VendorListSerializer


class FavoriteCreateSerializer(serializers.Serializer):
    vendor_id = serializers.UUIDField()


class FavoriteSerializer(serializers.ModelSerializer):
    vendor = VendorListSerializer(read_only=True)

    class Meta:
        model = Favorite
        fields = (
            "id",
            "vendor",
            "created_at",
        )