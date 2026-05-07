from rest_framework import serializers

from apps.common.validators import normalize_phone, validate_kyrgyz_phone
from apps.leads.models import Lead, LeadStatus
from apps.vendors.serializers import VendorListSerializer


class LeadWhatsAppCreateSerializer(serializers.Serializer):
    vendor_id = serializers.UUIDField()
    client_name = serializers.CharField(
        max_length=255,
        required=False,
        allow_blank=True,
    )
    client_phone = serializers.CharField(
        max_length=20,
        required=False,
        allow_blank=True,
    )
    event_date = serializers.DateField(
        required=False,
        allow_null=True,
    )
    guests_count = serializers.IntegerField(
        required=False,
        allow_null=True,
        min_value=1,
    )
    message = serializers.CharField(
        required=False,
        allow_blank=True,
    )

    def validate_client_phone(self, value: str) -> str:
        if not value:
            return ""

        normalized = normalize_phone(value)
        validate_kyrgyz_phone(normalized)
        return normalized


class LeadWhatsAppResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lead
        fields = (
            "id",
            "status",
            "whatsapp_redirect_url",
            "created_at",
        )


class LeadSerializer(serializers.ModelSerializer):
    vendor = VendorListSerializer(read_only=True)

    class Meta:
        model = Lead
        fields = (
            "id",
            "vendor",
            "client_name",
            "client_phone",
            "event_date",
            "guests_count",
            "message",
            "source",
            "status",
            "whatsapp_redirect_url",
            "created_at",
            "updated_at",
        )


class LeadStatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=LeadStatus.choices,
    )