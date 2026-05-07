from rest_framework import serializers

from apps.catalog.serializers import CategorySerializer, CitySerializer
from apps.vendors.models import Vendor, VendorService


class VendorServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = VendorService
        fields = (
            "id",
            "title",
            "description",
            "price_from",
            "price_to",
            "is_active",
            "created_at",
            "updated_at",
        )


class VendorServiceCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = VendorService
        fields = (
            "title",
            "description",
            "price_from",
            "price_to",
            "is_active",
        )


class VendorListSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    city = CitySerializer(read_only=True)
    is_favorited = serializers.SerializerMethodField()

    class Meta:
        model = Vendor
        fields = (
            "id",
            "business_name",
            "slug",
            "category",
            "city",
            "description",
            "address",
            "logo",
            "cover_image",
            "price_from",
            "is_featured",
            "rating_avg",
            "reviews_count",
            "is_favorited",
        )

    def get_is_favorited(self, obj: Vendor) -> bool:
        return bool(getattr(obj, "is_favorited", False))


class VendorDetailSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    city = CitySerializer(read_only=True)
    services = VendorServiceSerializer(many=True, read_only=True)
    is_favorited = serializers.SerializerMethodField()

    class Meta:
        model = Vendor
        fields = (
            "id",
            "business_name",
            "slug",
            "category",
            "city",
            "description",
            "address",
            "latitude",
            "longitude",
            "phone",
            "whatsapp_phone",
            "email",
            "instagram_url",
            "website_url",
            "logo",
            "cover_image",
            "price_from",
            "status",
            "rejection_reason",
            "is_featured",
            "rating_avg",
            "reviews_count",
            "leads_count",
            "is_favorited",
            "services",
            "created_at",
            "updated_at",
        )

    def get_is_favorited(self, obj: Vendor) -> bool:
        return bool(getattr(obj, "is_favorited", False))


class VendorCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vendor
        fields = (
            "category",
            "city",
            "business_name",
            "description",
            "address",
            "latitude",
            "longitude",
            "phone",
            "whatsapp_phone",
            "email",
            "instagram_url",
            "website_url",
            "logo",
            "cover_image",
            "price_from",
        )


class VendorUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vendor
        fields = (
            "category",
            "city",
            "business_name",
            "description",
            "address",
            "latitude",
            "longitude",
            "phone",
            "whatsapp_phone",
            "email",
            "instagram_url",
            "website_url",
            "logo",
            "cover_image",
            "price_from",
        )


class VendorModerationSerializer(serializers.Serializer):
    action = serializers.ChoiceField(
        choices=[
            "approve",
            "reject",
            "block",
        ],
    )
    reason = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=3000,
    )


class VendorDashboardSummarySerializer(serializers.Serializer):
    vendors_total = serializers.IntegerField()
    vendors_draft = serializers.IntegerField()
    vendors_pending_moderation = serializers.IntegerField()
    vendors_active = serializers.IntegerField()
    vendors_rejected = serializers.IntegerField()
    vendors_blocked = serializers.IntegerField()

    leads_total = serializers.IntegerField()
    leads_new = serializers.IntegerField()
    leads_in_progress = serializers.IntegerField()
    leads_completed = serializers.IntegerField()
    leads_cancelled = serializers.IntegerField()
    leads_spam = serializers.IntegerField()

    reviews_total = serializers.IntegerField()
    reviews_pending = serializers.IntegerField()
    reviews_approved = serializers.IntegerField()
    reviews_rejected = serializers.IntegerField()
    reviews_hidden = serializers.IntegerField()

    media_total = serializers.IntegerField()
    media_pending = serializers.IntegerField()
    media_approved = serializers.IntegerField()
    media_rejected = serializers.IntegerField()

    rating_avg = serializers.DecimalField(max_digits=4, decimal_places=2)