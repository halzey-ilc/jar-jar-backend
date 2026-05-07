from django.core.exceptions import ValidationError
from django.db import transaction

from apps.analytics.models import EventLogType
from apps.analytics.services import create_event_log
from apps.favorites.models import Favorite
from apps.vendors.models import Vendor, VendorStatus


@transaction.atomic
def add_favorite(*, user, vendor_id: str, request=None) -> Favorite:
    vendor = Vendor.objects.filter(
        id=vendor_id,
        status=VendorStatus.ACTIVE,
    ).first()

    if not vendor:
        raise ValidationError("Active vendor not found.")

    favorite, created = Favorite.objects.get_or_create(
        user=user,
        vendor=vendor,
    )

    if created:
        create_event_log(
            event_type=EventLogType.FAVORITE_ADDED,
            actor=user,
            entity_type="favorite",
            entity_id=favorite.id,
            request=request,
            metadata={
                "vendor_id": str(vendor.id),
                "vendor_name": vendor.business_name,
            },
        )

    return favorite


@transaction.atomic
def remove_favorite(*, user, vendor_id: str, request=None) -> None:
    favorite = Favorite.objects.filter(
        user=user,
        vendor_id=vendor_id,
    ).select_related("vendor").first()

    if not favorite:
        return

    favorite_id = favorite.id
    vendor_name = favorite.vendor.business_name

    favorite.delete()

    create_event_log(
        event_type=EventLogType.FAVORITE_REMOVED,
        actor=user,
        entity_type="favorite",
        entity_id=favorite_id,
        request=request,
        metadata={
            "vendor_id": str(vendor_id),
            "vendor_name": vendor_name,
        },
    )