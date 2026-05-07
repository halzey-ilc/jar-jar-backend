from rest_framework import serializers

from apps.authentication.models import PhoneOTPPurpose
from apps.authentication.services import authenticate_with_google, request_phone_otp, verify_phone_otp
from apps.common.validators import normalize_phone, validate_kyrgyz_phone
from apps.users.models import UserRole


class AuthUserSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    phone = serializers.CharField(allow_null=True)
    email = serializers.EmailField(allow_null=True)
    full_name = serializers.CharField()
    avatar_url = serializers.CharField()
    role = serializers.CharField()
    is_phone_verified = serializers.BooleanField()
    is_email_verified = serializers.BooleanField()


class TokenPairSerializer(serializers.Serializer):
    access = serializers.CharField()
    refresh = serializers.CharField()


class AuthResponseSerializer(serializers.Serializer):
    user = AuthUserSerializer()
    tokens = TokenPairSerializer()


class PhoneOTPRequestSerializer(serializers.Serializer):
    phone = serializers.CharField(max_length=20)
    purpose = serializers.ChoiceField(
        choices=PhoneOTPPurpose.choices,
        default=PhoneOTPPurpose.LOGIN,
    )

    def validate_phone(self, value: str) -> str:
        normalized = normalize_phone(value)
        validate_kyrgyz_phone(normalized)
        return normalized

    def create(self, validated_data: dict) -> dict:
        return request_phone_otp(
            phone=validated_data["phone"],
            purpose=validated_data["purpose"],
        )


class PhoneOTPRequestResponseSerializer(serializers.Serializer):
    phone = serializers.CharField()
    purpose = serializers.CharField()
    expires_in = serializers.IntegerField()
    debug_code = serializers.CharField(required=False)


class PhoneOTPVerifySerializer(serializers.Serializer):
    phone = serializers.CharField(max_length=20)
    code = serializers.CharField(min_length=4, max_length=10)
    purpose = serializers.ChoiceField(
        choices=PhoneOTPPurpose.choices,
        default=PhoneOTPPurpose.LOGIN,
    )

    def validate_phone(self, value: str) -> str:
        normalized = normalize_phone(value)
        validate_kyrgyz_phone(normalized)
        return normalized

    def create(self, validated_data: dict) -> dict:
        return verify_phone_otp(
            phone=validated_data["phone"],
            code=validated_data["code"],
            purpose=validated_data["purpose"],
        )


class GoogleAuthSerializer(serializers.Serializer):
    id_token = serializers.CharField()
    account_type = serializers.ChoiceField(
        choices=[
            UserRole.CLIENT,
            UserRole.VENDOR,
        ],
        required=False,
        default=UserRole.CLIENT,
    )

    def create(self, validated_data: dict) -> dict:
        return authenticate_with_google(
            id_token=validated_data["id_token"],
            account_type=validated_data["account_type"],
        )