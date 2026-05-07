from rest_framework import serializers

from apps.reviews.models import Review, ReviewStatus
from apps.vendors.serializers import VendorListSerializer


class ReviewCreateSerializer(serializers.Serializer):
    vendor_id = serializers.UUIDField()
    rating = serializers.IntegerField(
        min_value=1,
        max_value=5,
    )
    comment = serializers.CharField(
        min_length=3,
        max_length=3000,
    )


class ReviewModerationSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=[
            ReviewStatus.APPROVED,
            ReviewStatus.REJECTED,
            ReviewStatus.HIDDEN,
        ],
    )
    moderation_note = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=3000,
    )


class ReviewSerializer(serializers.ModelSerializer):
    vendor = VendorListSerializer(read_only=True)
    user = serializers.SerializerMethodField()

    class Meta:
        model = Review
        fields = (
            "id",
            "vendor",
            "user",
            "rating",
            "comment",
            "status",
            "moderation_note",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "vendor",
            "user",
            "status",
            "moderation_note",
            "created_at",
            "updated_at",
        )

    def get_user(self, obj: Review) -> dict:
        return {
            "id": obj.user.id,
            "full_name": obj.user.full_name,
            "avatar": obj.user.avatar.url if obj.user.avatar else None,
            "avatar_url": obj.user.avatar_url,
        }


class PublicReviewSerializer(serializers.ModelSerializer):
    user = serializers.SerializerMethodField()

    class Meta:
        model = Review
        fields = (
            "id",
            "user",
            "rating",
            "comment",
            "created_at",
        )

    def get_user(self, obj: Review) -> dict:
        return {
            "id": obj.user.id,
            "full_name": obj.user.full_name,
            "avatar": obj.user.avatar.url if obj.user.avatar else None,
            "avatar_url": obj.user.avatar_url,
        }