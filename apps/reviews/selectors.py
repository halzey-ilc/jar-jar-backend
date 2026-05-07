from django.db.models import QuerySet

from apps.reviews.models import Review, ReviewStatus
from apps.vendors.models import VendorStatus


def review_public_vendor_list(vendor_slug: str) -> QuerySet[Review]:
    return (
        Review.objects.filter(
            vendor__slug=vendor_slug,
            vendor__status=VendorStatus.ACTIVE,
            status=ReviewStatus.APPROVED,
        )
        .select_related(
            "vendor",
            "vendor__city",
            "vendor__category",
            "user",
        )
        .order_by("-created_at")
    )


def review_user_list(user) -> QuerySet[Review]:
    return (
        Review.objects.filter(user=user)
        .select_related(
            "vendor",
            "vendor__city",
            "vendor__category",
            "user",
        )
        .order_by("-created_at")
    )


def review_user_get(user, review_id: str) -> Review:
    return review_user_list(user).get(id=review_id)