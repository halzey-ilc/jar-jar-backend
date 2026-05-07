from django.db.models import QuerySet

from apps.mediafiles.models import MediaFile, MediaFileStatus
from apps.vendors.models import VendorStatus


def media_file_user_list(user) -> QuerySet[MediaFile]:
    return (
        MediaFile.objects.filter(owner=user)
        .select_related("vendor", "vendor__city", "vendor__category")
        .order_by("ordering", "-created_at")
    )


def media_file_user_get(user, media_id: str) -> MediaFile:
    return media_file_user_list(user).get(id=media_id)


def media_file_vendor_public_list(vendor_slug: str) -> QuerySet[MediaFile]:
    return (
        MediaFile.objects.filter(
            vendor__slug=vendor_slug,
            vendor__status=VendorStatus.ACTIVE,
            status=MediaFileStatus.APPROVED,
            is_public=True,
        )
        .select_related("vendor")
        .order_by("ordering", "-created_at")
    )