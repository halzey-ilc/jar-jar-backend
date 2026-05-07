from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import status
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.generics import GenericAPIView, ListAPIView
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response

from apps.reviews.filters import ReviewFilter
from apps.reviews.models import Review
from apps.reviews.selectors import review_public_vendor_list, review_user_get, review_user_list
from apps.reviews.serializers import (
    PublicReviewSerializer,
    ReviewCreateSerializer,
    ReviewModerationSerializer,
    ReviewSerializer,
)
from apps.reviews.services import create_review, update_review_status
from apps.users.permissions import IsPhoneVerified


def raise_drf_validation_error(exc: DjangoValidationError) -> None:
    if hasattr(exc, "message_dict"):
        raise ValidationError(exc.message_dict)

    raise ValidationError(exc.messages)


class VendorPublicReviewListAPIView(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = PublicReviewSerializer
    filterset_class = ReviewFilter
    ordering_fields = (
        "created_at",
        "rating",
    )
    ordering = (
        "-created_at",
    )

    def get_queryset(self):
        return review_public_vendor_list(
            vendor_slug=self.kwargs["vendor_slug"],
        )


class ReviewCreateAPIView(GenericAPIView):
    permission_classes = [
        IsAuthenticated,
        IsPhoneVerified,
    ]
    serializer_class = ReviewCreateSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            review = create_review(
                user=request.user,
                data=serializer.validated_data,
                request=request,
            )
        except DjangoValidationError as exc:
            raise_drf_validation_error(exc)

        response_serializer = ReviewSerializer(review)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class MyReviewListAPIView(ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ReviewSerializer
    filterset_class = ReviewFilter
    search_fields = (
        "comment",
        "vendor__business_name",
    )
    ordering_fields = (
        "created_at",
        "rating",
        "status",
    )
    ordering = (
        "-created_at",
    )

    def get_queryset(self):
        return review_user_list(self.request.user)


class MyReviewDetailAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get_object(self):
        try:
            return review_user_get(
                user=self.request.user,
                review_id=self.kwargs["review_id"],
            )
        except Exception as exc:
            raise NotFound("Review not found.") from exc

    def get(self, request, *args, **kwargs):
        review = self.get_object()
        serializer = ReviewSerializer(review)
        return Response(serializer.data, status=status.HTTP_200_OK)


class AdminReviewListAPIView(ListAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = ReviewSerializer
    filterset_class = ReviewFilter
    search_fields = (
        "comment",
        "vendor__business_name",
        "user__phone",
        "user__email",
        "user__full_name",
    )
    ordering_fields = (
        "created_at",
        "rating",
        "status",
    )
    ordering = (
        "-created_at",
    )

    def get_queryset(self):
        return (
            Review.objects.all()
            .select_related(
                "vendor",
                "vendor__city",
                "vendor__category",
                "user",
            )
            .order_by("-created_at")
        )


class AdminReviewModerationAPIView(GenericAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = ReviewModerationSerializer

    def get_object(self):
        try:
            return (
                Review.objects.select_related(
                    "vendor",
                    "vendor__city",
                    "vendor__category",
                    "user",
                )
                .get(id=self.kwargs["review_id"])
            )
        except Exception as exc:
            raise NotFound("Review not found.") from exc

    def get(self, request, *args, **kwargs):
        review = self.get_object()
        serializer = ReviewSerializer(review)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, *args, **kwargs):
        review = self.get_object()

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            review = update_review_status(
                review=review,
                status=serializer.validated_data["status"],
                moderation_note=serializer.validated_data.get("moderation_note", ""),
                actor=request.user,
                request=request,
            )
        except DjangoValidationError as exc:
            raise_drf_validation_error(exc)

        response_serializer = ReviewSerializer(review)
        return Response(response_serializer.data, status=status.HTTP_200_OK)