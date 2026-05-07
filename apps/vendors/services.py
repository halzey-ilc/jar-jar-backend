from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.text import slugify

from apps.analytics.models import EventLogType
from apps.analytics.services import create_event_log
from apps.notifications.models import NotificationType
from apps.notifications.services import create_notification
from apps.users.models import UserRole
from apps.vendors.models import Vendor, VendorService, VendorStatus


def generate_unique_vendor_slug(business_name: str) -> str:
    base_slug = slugify(business_name, allow_unicode=True) or "vendor"
    slug = base_slug
    counter = 2

    while Vendor.objects.filter(slug=slug).exists():
        slug = f"{base_slug}-{counter}"
        counter += 1

    return slug


@transaction.atomic
def create_vendor(*, user, data: dict, request=None) -> Vendor:
    if not user.is_authenticated:
        raise ValidationError("Authentication is required.")

    if not user.is_phone_verified:
        raise ValidationError("Phone verification is required.")

    if user.role != UserRole.VENDOR:
        user.role = UserRole.VENDOR
        user.save(update_fields=["role", "updated_at"])

    vendor = Vendor(
        owner=user,
        slug=generate_unique_vendor_slug(data["business_name"]),
        status=VendorStatus.PENDING_MODERATION,
        **data,
    )
    vendor.full_clean()
    vendor.save()

    create_event_log(
        event_type=EventLogType.VENDOR_CREATED,
        actor=user,
        entity_type="vendor",
        entity_id=vendor.id,
        request=request,
        metadata={
            "business_name": vendor.business_name,
            "status": vendor.status,
        },
    )

    return vendor


@transaction.atomic
def update_vendor(*, vendor: Vendor, data: dict, actor=None, request=None) -> Vendor:
    moderation_fields = {
        "category",
        "city",
        "business_name",
        "description",
        "address",
        "phone",
        "whatsapp_phone",
        "email",
        "instagram_url",
        "website_url",
        "logo",
        "cover_image",
        "price_from",
    }

    touched_moderation_field = False

    for field, value in data.items():
        setattr(vendor, field, value)

        if field in moderation_fields:
            touched_moderation_field = True

    old_status = vendor.status

    if touched_moderation_field and vendor.status in {
        VendorStatus.ACTIVE,
        VendorStatus.REJECTED,
    }:
        vendor.status = VendorStatus.PENDING_MODERATION
        vendor.rejection_reason = ""

    vendor.full_clean()
    vendor.save()

    create_event_log(
        event_type=EventLogType.VENDOR_UPDATED,
        actor=actor,
        entity_type="vendor",
        entity_id=vendor.id,
        request=request,
        metadata={
            "business_name": vendor.business_name,
            "old_status": old_status,
            "new_status": vendor.status,
            "updated_fields": list(data.keys()),
        },
    )

    return vendor


@transaction.atomic
def approve_vendor(*, vendor: Vendor, actor=None, request=None) -> Vendor:
    old_status = vendor.status

    vendor.status = VendorStatus.ACTIVE
    vendor.rejection_reason = ""
    vendor.full_clean()
    vendor.save(update_fields=["status", "rejection_reason", "updated_at"])

    create_notification(
        user=vendor.owner,
        type=NotificationType.VENDOR_APPROVED,
        title="Бизнес одобрен",
        body=f"Ваш бизнес {vendor.business_name} опубликован.",
        action_url=f"/business/vendors/{vendor.id}",
        data={
            "vendor_id": str(vendor.id),
            "old_status": old_status,
            "new_status": vendor.status,
        },
    )

    create_event_log(
        event_type=EventLogType.VENDOR_UPDATED,
        actor=actor,
        entity_type="vendor",
        entity_id=vendor.id,
        request=request,
        metadata={
            "action": "approve",
            "old_status": old_status,
            "new_status": vendor.status,
        },
    )

    return vendor


@transaction.atomic
def reject_vendor(*, vendor: Vendor, reason: str, actor=None, request=None) -> Vendor:
    old_status = vendor.status

    vendor.status = VendorStatus.REJECTED
    vendor.rejection_reason = reason
    vendor.full_clean()
    vendor.save(update_fields=["status", "rejection_reason", "updated_at"])

    create_notification(
        user=vendor.owner,
        type=NotificationType.VENDOR_REJECTED,
        title="Бизнес отклонён",
        body=reason or f"Ваш бизнес {vendor.business_name} отклонён модератором.",
        action_url=f"/business/vendors/{vendor.id}",
        data={
            "vendor_id": str(vendor.id),
            "old_status": old_status,
            "new_status": vendor.status,
            "reason": reason,
        },
    )

    create_event_log(
        event_type=EventLogType.VENDOR_UPDATED,
        actor=actor,
        entity_type="vendor",
        entity_id=vendor.id,
        request=request,
        metadata={
            "action": "reject",
            "old_status": old_status,
            "new_status": vendor.status,
            "reason": reason,
        },
    )

    return vendor


@transaction.atomic
def block_vendor(*, vendor: Vendor, reason: str = "", actor=None, request=None) -> Vendor:
    old_status = vendor.status

    vendor.status = VendorStatus.BLOCKED
    vendor.rejection_reason = reason
    vendor.full_clean()
    vendor.save(update_fields=["status", "rejection_reason", "updated_at"])

    create_notification(
        user=vendor.owner,
        type=NotificationType.SYSTEM,
        title="Бизнес заблокирован",
        body=reason or f"Ваш бизнес {vendor.business_name} заблокирован.",
        action_url=f"/business/vendors/{vendor.id}",
        data={
            "vendor_id": str(vendor.id),
            "old_status": old_status,
            "new_status": vendor.status,
            "reason": reason,
        },
    )

    create_event_log(
        event_type=EventLogType.VENDOR_UPDATED,
        actor=actor,
        entity_type="vendor",
        entity_id=vendor.id,
        request=request,
        metadata={
            "action": "block",
            "old_status": old_status,
            "new_status": vendor.status,
            "reason": reason,
        },
    )

    return vendor


def track_vendor_view(*, vendor: Vendor, actor=None, request=None) -> None:
    create_event_log(
        event_type=EventLogType.VENDOR_VIEWED,
        actor=actor,
        entity_type="vendor",
        entity_id=vendor.id,
        request=request,
        metadata={
            "vendor_id": str(vendor.id),
            "business_name": vendor.business_name,
            "city": vendor.city.slug if vendor.city else "",
            "category": vendor.category.slug if vendor.category else "",
        },
    )


def validate_service_prices(*, price_from, price_to) -> None:
    if price_from is not None and price_to is not None and price_to < price_from:
        raise ValidationError("price_to cannot be lower than price_from.")


@transaction.atomic
def create_vendor_service(*, vendor: Vendor, data: dict, actor=None, request=None) -> VendorService:
    validate_service_prices(
        price_from=data.get("price_from"),
        price_to=data.get("price_to"),
    )

    service = VendorService(
        vendor=vendor,
        **data,
    )
    service.full_clean()
    service.save()

    create_event_log(
        event_type=EventLogType.VENDOR_UPDATED,
        actor=actor,
        entity_type="vendor_service",
        entity_id=service.id,
        request=request,
        metadata={
            "action": "service_created",
            "vendor_id": str(vendor.id),
            "title": service.title,
        },
    )

    return service


@transaction.atomic
def update_vendor_service(*, service: VendorService, data: dict, actor=None, request=None) -> VendorService:
    for field, value in data.items():
        setattr(service, field, value)

    validate_service_prices(
        price_from=service.price_from,
        price_to=service.price_to,
    )

    service.full_clean()
    service.save()

    create_event_log(
        event_type=EventLogType.VENDOR_UPDATED,
        actor=actor,
        entity_type="vendor_service",
        entity_id=service.id,
        request=request,
        metadata={
            "action": "service_updated",
            "vendor_id": str(service.vendor_id),
            "updated_fields": list(data.keys()),
        },
    )

    return service


@transaction.atomic
def delete_vendor_service(*, service: VendorService, actor=None, request=None) -> None:
    service_id = service.id
    vendor_id = service.vendor_id
    title = service.title

    service.delete()

    create_event_log(
        event_type=EventLogType.VENDOR_UPDATED,
        actor=actor,
        entity_type="vendor_service",
        entity_id=service_id,
        request=request,
        metadata={
            "action": "service_deleted",
            "vendor_id": str(vendor_id),
            "title": title,
        },
    )