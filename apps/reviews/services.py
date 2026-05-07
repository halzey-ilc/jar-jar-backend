from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Avg, Count

from apps.analytics.models import EventLogType
from apps.analytics.services import create_event_log
from apps.notifications.models import NotificationType
from apps.notifications.services import create_notification
from apps.reviews.models import Review, ReviewStatus
from apps.vendors.models import Vendor, VendorStatus


def recalculate_vendor_review_stats(*, vendor: Vendor) -> None:
    stats = Review.objects.filter(
        vendor=vendor,
        status=ReviewStatus.APPROVED,
    ).aggregate(
        reviews_count=Count("id"),
        rating_avg=Avg("rating"),
    )

    reviews_count = stats["reviews_count"] or 0
    rating_avg = stats["rating_avg"] or Decimal("0.00")

    Vendor.objects.filter(id=vendor.id).update(
        reviews_count=reviews_count,
        rating_avg=round(Decimal(str(rating_avg)), 2),
    )


@transaction.atomic
def create_review(*, user, data: dict, request=None) -> Review:
    if not user.is_authenticated:
        raise ValidationError("Authentication is required.")

    if not user.is_phone_verified:
        raise ValidationError("Phone verification is required.")

    vendor = (
        Vendor.objects.select_related("owner", "city", "category")
        .filter(
            id=data["vendor_id"],
            status=VendorStatus.ACTIVE,
        )
        .first()
    )

    if not vendor:
        raise ValidationError("Active vendor not found.")

    if vendor.owner_id == user.id:
        raise ValidationError("Vendor owner cannot review own vendor profile.")

    if Review.objects.filter(vendor=vendor, user=user).exists():
        raise ValidationError("You already reviewed this vendor.")

    review = Review(
        vendor=vendor,
        user=user,
        rating=data["rating"],
        comment=data["comment"],
        status=ReviewStatus.PENDING,
    )
    review.full_clean()
    review.save()

    create_notification(
        user=vendor.owner,
        type=NotificationType.REVIEW_CREATED,
        title="Новый отзыв",
        body=f"Новый отзыв для {vendor.business_name} ожидает модерации.",
        action_url=f"/business/reviews/{review.id}",
        data={
            "review_id": str(review.id),
            "vendor_id": str(vendor.id),
            "vendor_name": vendor.business_name,
            "rating": review.rating,
        },
    )

    create_event_log(
        event_type=EventLogType.REVIEW_CREATED,
        actor=user,
        entity_type="review",
        entity_id=review.id,
        request=request,
        metadata={
            "vendor_id": str(vendor.id),
            "vendor_name": vendor.business_name,
            "rating": review.rating,
            "status": review.status,
        },
    )

    return review


@transaction.atomic
def update_review_status(
    *,
    review: Review,
    status: str,
    moderation_note: str = "",
    actor=None,
    request=None,
) -> Review:
    if status not in ReviewStatus.values:
        raise ValidationError("Invalid review status.")

    old_status = review.status

    review.status = status

    if moderation_note:
        review.moderation_note = moderation_note

    review.full_clean()
    review.save(update_fields=["status", "moderation_note", "updated_at"])

    recalculate_vendor_review_stats(vendor=review.vendor)

    if status == ReviewStatus.APPROVED:
        create_notification(
            user=review.user,
            type=NotificationType.REVIEW_APPROVED,
            title="Отзыв опубликован",
            body=f"Ваш отзыв о {review.vendor.business_name} опубликован.",
            action_url=f"/vendors/{review.vendor.slug}",
            data={
                "review_id": str(review.id),
                "vendor_id": str(review.vendor_id),
                "old_status": old_status,
                "new_status": status,
            },
        )

    if status == ReviewStatus.REJECTED:
        create_notification(
            user=review.user,
            type=NotificationType.SYSTEM,
            title="Отзыв отклонён",
            body=moderation_note or f"Ваш отзыв о {review.vendor.business_name} отклонён.",
            action_url=f"/profile/reviews/{review.id}",
            data={
                "review_id": str(review.id),
                "vendor_id": str(review.vendor_id),
                "old_status": old_status,
                "new_status": status,
                "moderation_note": moderation_note,
            },
        )

    create_event_log(
        event_type=EventLogType.SYSTEM,
        actor=actor,
        entity_type="review",
        entity_id=review.id,
        request=request,
        metadata={
            "action": "review_moderation",
            "old_status": old_status,
            "new_status": status,
            "moderation_note": moderation_note,
            "vendor_id": str(review.vendor_id),
        },
    )

    return review