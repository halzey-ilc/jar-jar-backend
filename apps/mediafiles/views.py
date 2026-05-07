from django.core.exceptions import ObjectDoesNotExist
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import status
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.generics import GenericAPIView, ListAPIView
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response

from apps.mediafiles.filters import MediaFileFilter
from apps.mediafiles.models import MediaFile
from apps.mediafiles.selectors import (
    media_file_user_get,
    media_file_user_list,
    media_file_vendor_public_list,
)
from apps.mediafiles.serializers import (
    MediaFileModerationSerializer,
    MediaFileSerializer,
    MediaFileUpdateSerializer,
    MediaFileUploadSerializer,
)
from apps.mediafiles.services import create_media_file, delete_media_file, moderate_media_file, update_media_file
from apps.users.permissions import IsPhoneVerified


def raise_drf_validation_error(exc: DjangoValidationError) -> None:
    if hasattr(exc, "message_dict"):
        raise ValidationError(exc.message_dict)

    raise ValidationError(exc.messages)


class MediaFileListUploadAPIView(GenericAPIView):
    permission_classes = [
        IsAuthenticated,
        IsPhoneVerified,
    ]
    filterset_class = MediaFileFilter
    search_fields = (
        "original_name",
        "alt_text",
        "vendor__business_name",
    )
    ordering_fields = (
        "created_at",
        "ordering",
        "size_bytes",
    )
    ordering = (
        "ordering",
        "-created_at",
    )

    def get(self, request, *args, **kwargs):
        queryset = media_file_user_list(request.user)
        queryset = self.filter_queryset(queryset)
        serializer = MediaFileSerializer(
            queryset,
            many=True,
            context={"request": request},
        )
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        serializer = MediaFileUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            media_file = create_media_file(
                user=request.user,
                data=serializer.validated_data,
                request=request,
            )
        except DjangoValidationError as exc:
            raise_drf_validation_error(exc)

        response_serializer = MediaFileSerializer(
            media_file,
            context={"request": request},
        )
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class MediaFileDetailAPIView(GenericAPIView):
    permission_classes = [
        IsAuthenticated,
        IsPhoneVerified,
    ]

    def get_object(self):
        try:
            return media_file_user_get(
                user=self.request.user,
                media_id=self.kwargs["media_id"],
            )
        except ObjectDoesNotExist as exc:
            raise NotFound("Media file not found.") from exc

    def get(self, request, *args, **kwargs):
        media_file = self.get_object()
        serializer = MediaFileSerializer(
            media_file,
            context={"request": request},
        )
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, *args, **kwargs):
        media_file = self.get_object()

        serializer = MediaFileUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            media_file = update_media_file(
                media_file=media_file,
                data=serializer.validated_data,
            )
        except DjangoValidationError as exc:
            raise_drf_validation_error(exc)

        response_serializer = MediaFileSerializer(
            media_file,
            context={"request": request},
        )
        return Response(response_serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, *args, **kwargs):
        media_file = self.get_object()
        delete_media_file(media_file=media_file)
        return Response(status=status.HTTP_204_NO_CONTENT)


class VendorPublicMediaFileListAPIView(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = MediaFileSerializer
    filterset_class = MediaFileFilter
    ordering_fields = (
        "ordering",
        "created_at",
    )
    ordering = (
        "ordering",
        "-created_at",
    )

    def get_queryset(self):
        return media_file_vendor_public_list(
            vendor_slug=self.kwargs["vendor_slug"],
        )

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["request"] = self.request
        return context


class AdminMediaFileListAPIView(ListAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = MediaFileSerializer
    filterset_class = MediaFileFilter
    search_fields = (
        "original_name",
        "alt_text",
        "owner__phone",
        "owner__email",
        "vendor__business_name",
    )
    ordering_fields = (
        "created_at",
        "ordering",
        "size_bytes",
    )
    ordering = (
        "-created_at",
    )

    def get_queryset(self):
        return (
            MediaFile.objects.all()
            .select_related(
                "owner",
                "vendor",
                "vendor__city",
                "vendor__category",
            )
            .order_by("-created_at")
        )

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["request"] = self.request
        return context


class AdminMediaFileModerationAPIView(GenericAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = MediaFileModerationSerializer

    def get_object(self):
        try:
            return (
                MediaFile.objects.select_related(
                    "owner",
                    "vendor",
                    "vendor__city",
                    "vendor__category",
                )
                .get(id=self.kwargs["media_id"])
            )
        except ObjectDoesNotExist as exc:
            raise NotFound("Media file not found.") from exc

    def get(self, request, *args, **kwargs):
        media_file = self.get_object()
        serializer = MediaFileSerializer(
            media_file,
            context={"request": request},
        )
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, *args, **kwargs):
        media_file = self.get_object()

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            media_file = moderate_media_file(
                media_file=media_file,
                status=serializer.validated_data["status"],
                rejection_reason=serializer.validated_data.get("rejection_reason", ""),
                actor=request.user,
                request=request,
            )
        except DjangoValidationError as exc:
            raise_drf_validation_error(exc)

        response_serializer = MediaFileSerializer(
            media_file,
            context={"request": request},
        )
        return Response(response_serializer.data, status=status.HTTP_200_OK)