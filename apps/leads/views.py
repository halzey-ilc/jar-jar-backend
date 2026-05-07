from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import status
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.generics import GenericAPIView, ListAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.leads.filters import LeadFilter
from apps.leads.selectors import lead_vendor_dashboard_get, lead_vendor_dashboard_list
from apps.leads.serializers import (
    LeadSerializer,
    LeadStatusUpdateSerializer,
    LeadWhatsAppCreateSerializer,
    LeadWhatsAppResponseSerializer,
)
from apps.leads.services import create_whatsapp_lead, update_lead_status


def raise_drf_validation_error(exc: DjangoValidationError) -> None:
    if hasattr(exc, "message_dict"):
        raise ValidationError(exc.message_dict)

    raise ValidationError(exc.messages)


class LeadWhatsAppCreateAPIView(GenericAPIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    serializer_class = LeadWhatsAppCreateSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user if request.user and request.user.is_authenticated else None

        try:
            lead = create_whatsapp_lead(
                vendor_id=serializer.validated_data["vendor_id"],
                client=user,
                data=serializer.validated_data,
                request=request,
            )
        except DjangoValidationError as exc:
            raise_drf_validation_error(exc)

        response_serializer = LeadWhatsAppResponseSerializer(lead)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class MyVendorLeadListAPIView(ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = LeadSerializer
    filterset_class = LeadFilter
    search_fields = (
        "client_name",
        "client_phone",
        "message",
        "vendor__business_name",
    )
    ordering_fields = (
        "created_at",
        "event_date",
        "status",
    )
    ordering = (
        "-created_at",
    )

    def get_queryset(self):
        return lead_vendor_dashboard_list(self.request.user)


class MyVendorLeadDetailAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get_object(self):
        try:
            return lead_vendor_dashboard_get(
                user=self.request.user,
                lead_id=self.kwargs["lead_id"],
            )
        except Exception as exc:
            raise NotFound("Lead not found.") from exc

    def get(self, request, *args, **kwargs):
        lead = self.get_object()
        serializer = LeadSerializer(lead)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, *args, **kwargs):
        lead = self.get_object()

        serializer = LeadStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            lead = update_lead_status(
                lead=lead,
                status=serializer.validated_data["status"],
                actor=request.user,
                request=request,
            )
        except DjangoValidationError as exc:
            raise_drf_validation_error(exc)

        response_serializer = LeadSerializer(lead)
        return Response(response_serializer.data, status=status.HTTP_200_OK)