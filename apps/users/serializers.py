from rest_framework import serializers

from apps.users.models import User


class UserProfileSerializer(serializers.ModelSerializer):
    avatar = serializers.ImageField(required=False, allow_null=True)

    class Meta:
        model = User
        fields = (
            "id",
            "phone",
            "email",
            "full_name",
            "avatar",
            "avatar_url",
            "role",
            "is_phone_verified",
            "is_email_verified",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "phone",
            "email",
            "avatar_url",
            "role",
            "is_phone_verified",
            "is_email_verified",
            "created_at",
            "updated_at",
        )


class UserProfileUpdateSerializer(serializers.ModelSerializer):
    avatar = serializers.ImageField(required=False, allow_null=True)

    class Meta:
        model = User
        fields = (
            "full_name",
            "avatar",
        )

    def update(self, instance: User, validated_data: dict) -> User:
        instance.full_name = validated_data.get("full_name", instance.full_name)

        if "avatar" in validated_data:
            instance.avatar = validated_data["avatar"]

        instance.full_clean()
        instance.save(
            update_fields=[
                "full_name",
                "avatar",
                "updated_at",
            ]
        )
        return instance