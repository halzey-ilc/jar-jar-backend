import re
from urllib.parse import quote

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import F

from apps.analytics.models import EventLogType
from apps.analytics.services import create_event_log
from apps.common.validators import normalize_phone, validate_kyrgyz_phone
from apps.leads.models import Lead, LeadSource, LeadStatus
from apps.notifications.models import NotificationType
from apps.notifications.services import create_notification
from apps.vendors.models import Vendor, VendorStatus


def get_client_ip(request) -> str | None:
    forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")

    if forwarded_for:
        return forwarded_for.split(",")[0].strip()

    return request.META.get("REMOTE_ADDR")


def phone_to_whatsapp_digits(phone: str) -> str:
    normalized = normalize_phone(phone)
    validate_kyrgyz_phone(normalized)
    return re.sub(r"\D", "", normalized)


def build_whatsapp_message(lead: Lead) -> str:
    lines = [
        "Здравствуйте! Я нашёл(ла) вас на jarjar.",
        f"Бизнес: {lead.vendor.business_name}",
    ]

    if lead.client_name:
        lines.append(f"Имя: {lead.client_name}")

    if lead.client_phone:
        lines.append(f"Телефон: {lead.client_phone}")

    if lead.event_date:
        lines.append(f"Дата мероприятия: {lead.event_date.isoformat()}")

    if lead.guests_count:
        lines.append(f"Количество гостей: {lead.guests_count}")

    if lead.message:
        lines.append(f"Комментарий: {lead.message}")

    return "\n".join(lines)


def build_whatsapp_redirect_url(*, vendor_phone: str, text: str) -> str:
    digits = phone_to_whatsapp_digits(vendor_phone)
    encoded_text = quote(text)
    return f"https://wa.me/{digits}?text={encoded_text}"


@transaction.atomic
def create_whatsapp_lead(
    *,
    vendor_id: str,
    client,
    data: dict,
    request=None,
) -> Lead:
    vendor = (
        Vendor.objects.select_for_update()
        .select_related("owner", "city", "category")
        .filter(
            id=vendor_id,
            status=VendorStatus.ACTIVE,
        )
        .first()
    )

    if not vendor:
        raise ValidationError("Active vendor not found.")

    if not vendor.whatsapp_phone:
        raise ValidationError("Vendor WhatsApp phone is not configured.")

    client_phone = data.get("client_phone", "")

    if client_phone:
        client_phone = normalize_phone(client_phone)
        validate_kyrgyz_phone(client_phone)

    lead = Lead(
        vendor=vendor,
        client=client if client and client.is_authenticated else None,
        client_name=data.get("client_name", ""),
        client_phone=client_phone,
        event_date=data.get("event_date"),
        guests_count=data.get("guests_count"),
        message=data.get("message", ""),
        source=LeadSource.WHATSAPP_CLICK,
        status=LeadStatus.NEW,
    )

    if request:
        lead.user_ip = get_client_ip(request)
        lead.user_agent = request.META.get("HTTP_USER_AGENT", "")

    lead.full_clean()
    lead.save()

    lead.whatsapp_redirect_url = build_whatsapp_redirect_url(
        vendor_phone=vendor.whatsapp_phone,
        text=build_whatsapp_message(lead),
    )
    lead.save(update_fields=["whatsapp_redirect_url", "updated_at"])

    Vendor.objects.filter(id=vendor.id).update(
        leads_count=F("leads_count") + 1,
    )

    create_notification(
        user=vendor.owner,
        type=NotificationType.LEAD_CREATED,
        title="Новая заявка",
        body=f"Новая заявка для {vendor.business_name}.",
        action_url=f"/business/leads/{lead.id}",
        data={
            "lead_id": str(lead.id),
            "vendor_id": str(vendor.id),
            "vendor_name": vendor.business_name,
        },
    )

    create_event_log(
        event_type=EventLogType.WHATSAPP_CLICK,
        actor=client,
        entity_type="lead",
        entity_id=lead.id,
        request=request,
        metadata={
            "vendor_id": str(vendor.id),
            "vendor_name": vendor.business_name,
            "whatsapp_redirect_url": lead.whatsapp_redirect_url,
        },
    )

    create_event_log(
        event_type=EventLogType.LEAD_CREATED,
        actor=client,
        entity_type="lead",
        entity_id=lead.id,
        request=request,
        metadata={
            "vendor_id": str(vendor.id),
            "vendor_name": vendor.business_name,
            "source": lead.source,
        },
    )

    return lead


@transaction.atomic
def update_lead_status(
    *,
    lead: Lead,
    status: str,
    actor=None,
    request=None,
) -> Lead:
    if status not in LeadStatus.values:
        raise ValidationError("Invalid lead status.")

    old_status = lead.status

    lead.status = status
    lead.full_clean()
    lead.save(update_fields=["status", "updated_at"])

    if lead.client:
        create_notification(
            user=lead.client,
            type=NotificationType.LEAD_STATUS_CHANGED,
            title="Статус заявки обновлён",
            body=f"Статус вашей заявки изменён: {old_status} → {status}.",
            action_url=f"/profile/leads/{lead.id}",
            data={
                "lead_id": str(lead.id),
                "vendor_id": str(lead.vendor_id),
                "old_status": old_status,
                "new_status": status,
            },
        )

    create_event_log(
        event_type=EventLogType.LEAD_STATUS_CHANGED,
        actor=actor,
        entity_type="lead",
        entity_id=lead.id,
        request=request,
        metadata={
            "old_status": old_status,
            "new_status": status,
            "vendor_id": str(lead.vendor_id),
        },
    )

    return lead