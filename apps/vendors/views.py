from django.core.exceptions import ObjectDoesNotExist
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import status
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.generics import GenericAPIView, ListAPIView, RetrieveAPIView
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response

from apps.users.permissions import IsPhoneVerified
from apps.vendors.filters import VendorFilter
from apps.vendors.selectors import (
    vendor_admin_get,
    vendor_admin_list,
    vendor_dashboard_summary,
    vendor_owner_get,
    vendor_owner_list,
    vendor_owner_service_get,
    vendor_owner_service_list,
    vendor_public_list,
)
from apps.vendors.serializers import (
    VendorCreateSerializer,
    VendorDashboardSummarySerializer,
    VendorDetailSerializer,
    VendorListSerializer,
    VendorModerationSerializer,
    VendorServiceCreateUpdateSerializer,
    VendorServiceSerializer,
    VendorUpdateSerializer,
)
from apps.vendors.services import (
    approve_vendor,
    block_vendor,
    create_vendor,
    create_vendor_service,
    delete_vendor_service,
    reject_vendor,
    track_vendor_view,
    update_vendor,
    update_vendor_service,
)


def raise_drf_validation_error(exc: DjangoValidationError) -> None:
    if hasattr(exc, "message_dict"):
        raise ValidationError(exc.message_dict)

    raise ValidationError(exc.messages)


class VendorListAPIView(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = VendorListSerializer
    filterset_class = VendorFilter
    search_fields = (
        "business_name",
        "description",
        "address",
        "city__name",
        "category__name",
    )
    ordering_fields = (
        "price_from",
        "rating_avg",
        "reviews_count",
        "created_at",
    )
    ordering = (
        "-is_featured",
        "-rating_avg",
        "-created_at",
    )

    def get_queryset(self):
        return vendor_public_list(user=self.request.user)


class VendorDetailAPIView(RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = VendorDetailSerializer
    lookup_field = "slug"

    def get_queryset(self):
        return vendor_public_list(user=self.request.user)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()

        actor = request.user if request.user and request.user.is_authenticated else None
        track_vendor_view(
            vendor=instance,
            actor=actor,
            request=request,
        )

        serializer = self.get_serializer(instance)
        return Response(serializer.data)


class MyVendorDashboardSummaryAPIView(GenericAPIView):
    permission_classes = [
        IsAuthenticated,
    ]

    def get(self, request, *args, **kwargs):
        data = vendor_dashboard_summary(request.user)
        serializer = VendorDashboardSummarySerializer(data)
        return Response(serializer.data, status=status.HTTP_200_OK)


class MyVendorListCreateAPIView(GenericAPIView):
    permission_classes = [
        IsAuthenticated,
        IsPhoneVerified,
    ]

    def get(self, request, *args, **kwargs):
        vendors = vendor_owner_list(request.user)
        serializer = VendorDetailSerializer(vendors, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        serializer = VendorCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            vendor = create_vendor(
                user=request.user,
                data=serializer.validated_data,
                request=request,
            )
        except DjangoValidationError as exc:
            raise_drf_validation_error(exc)

        response_serializer = VendorDetailSerializer(vendor)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class MyVendorDetailUpdateAPIView(GenericAPIView):
    permission_classes = [
        IsAuthenticated,
        IsPhoneVerified,
    ]

    def get_object(self):
        try:
            return vendor_owner_get(
                user=self.request.user,
                vendor_id=self.kwargs["vendor_id"],
            )
        except Exception as exc:
            raise NotFound("Vendor not found.") from exc

    def get(self, request, *args, **kwargs):
        vendor = self.get_object()
        serializer = VendorDetailSerializer(vendor)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request, *args, **kwargs):
        vendor = self.get_object()

        serializer = VendorUpdateSerializer(
            vendor,
            data=request.data,
        )
        serializer.is_valid(raise_exception=True)

        try:
            vendor = update_vendor(
                vendor=vendor,
                data=serializer.validated_data,
                actor=request.user,
                request=request,
            )
        except DjangoValidationError as exc:
            raise_drf_validation_error(exc)

        response_serializer = VendorDetailSerializer(vendor)
        return Response(response_serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, *args, **kwargs):
        vendor = self.get_object()

        serializer = VendorUpdateSerializer(
            vendor,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)

        try:
            vendor = update_vendor(
                vendor=vendor,
                data=serializer.validated_data,
                actor=request.user,
                request=request,
            )
        except DjangoValidationError as exc:
            raise_drf_validation_error(exc)

        response_serializer = VendorDetailSerializer(vendor)
        return Response(response_serializer.data, status=status.HTTP_200_OK)


class MyVendorServiceListCreateAPIView(GenericAPIView):
    permission_classes = [
        IsAuthenticated,
        IsPhoneVerified,
    ]

    def get_vendor(self):
        try:
            return vendor_owner_get(
                user=self.request.user,
                vendor_id=self.kwargs["vendor_id"],
            )
        except ObjectDoesNotExist as exc:
            raise NotFound("Vendor not found.") from exc

    def get(self, request, *args, **kwargs):
        vendor = self.get_vendor()
        services = vendor_owner_service_list(
            user=request.user,
            vendor_id=str(vendor.id),
        )
        serializer = VendorServiceSerializer(services, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        vendor = self.get_vendor()

        serializer = VendorServiceCreateUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            service = create_vendor_service(
                vendor=vendor,
                data=serializer.validated_data,
                actor=request.user,
                request=request,
            )
        except DjangoValidationError as exc:
            raise_drf_validation_error(exc)

        response_serializer = VendorServiceSerializer(service)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class MyVendorServiceDetailAPIView(GenericAPIView):
    permission_classes = [
        IsAuthenticated,
        IsPhoneVerified,
    ]

    def get_object(self):
        try:
            return vendor_owner_service_get(
                user=self.request.user,
                service_id=self.kwargs["service_id"],
            )
        except ObjectDoesNotExist as exc:
            raise NotFound("Vendor service not found.") from exc

    def get(self, request, *args, **kwargs):
        service = self.get_object()
        serializer = VendorServiceSerializer(service)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, *args, **kwargs):
        service = self.get_object()

        serializer = VendorServiceCreateUpdateSerializer(
            service,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)

        try:
            service = update_vendor_service(
                service=service,
                data=serializer.validated_data,
                actor=request.user,
                request=request,
            )
        except DjangoValidationError as exc:
            raise_drf_validation_error(exc)

        response_serializer = VendorServiceSerializer(service)
        return Response(response_serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, *args, **kwargs):
        service = self.get_object()

        delete_vendor_service(
            service=service,
            actor=request.user,
            request=request,
        )

        return Response(status=status.HTTP_204_NO_CONTENT)


class AdminVendorListAPIView(ListAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = VendorDetailSerializer
    filterset_class = VendorFilter
    search_fields = (
        "business_name",
        "description",
        "owner__phone",
        "owner__email",
        "whatsapp_phone",
        "city__name",
        "category__name",
    )
    ordering_fields = (
        "created_at",
        "updated_at",
        "rating_avg",
        "reviews_count",
        "leads_count",
        "price_from",
    )
    ordering = (
        "-created_at",
    )

    def get_queryset(self):
        return vendor_admin_list()


class AdminVendorModerationAPIView(GenericAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = VendorModerationSerializer

    def get_object(self):
        try:
            return vendor_admin_get(
                vendor_id=self.kwargs["vendor_id"],
            )
        except Exception as exc:
            raise NotFound("Vendor not found.") from exc

    def get(self, request, *args, **kwargs):
        vendor = self.get_object()
        serializer = VendorDetailSerializer(vendor)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, *args, **kwargs):
        vendor = self.get_object()

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        action = serializer.validated_data["action"]
        reason = serializer.validated_data.get("reason", "")

        try:
            if action == "approve":
                vendor = approve_vendor(
                    vendor=vendor,
                    actor=request.user,
                    request=request,
                )
            elif action == "reject":
                vendor = reject_vendor(
                    vendor=vendor,
                    reason=reason,
                    actor=request.user,
                    request=request,
                )
            elif action == "block":
                vendor = block_vendor(
                    vendor=vendor,
                    reason=reason,
                    actor=request.user,
                    request=request,
                )
            else:
                raise ValidationError({"action": "Unsupported action."})
        except DjangoValidationError as exc:
            raise_drf_validation_error(exc)

        response_serializer = VendorDetailSerializer(vendor)
        return Response(response_serializer.data, status=status.HTTP_200_OK)