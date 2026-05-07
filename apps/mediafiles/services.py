from PIL import Image
from django.core.exceptions import ValidationError
from django.db import transaction

from apps.analytics.models import EventLogType
from apps.analytics.services import create_event_log
from apps.mediafiles.models import MediaFile, MediaFileStatus, MediaFileType
from apps.notifications.models import NotificationType
from apps.notifications.services import create_notification
from apps.vendors.models import Vendor


IMAGE_MIME_PREFIX = "image/"
VIDEO_MIME_PREFIX = "video/"


def detect_file_type(mime_type: str) -> str:
    if mime_type.startswith(IMAGE_MIME_PREFIX):
        return MediaFileType.IMAGE

    if mime_type.startswith(VIDEO_MIME_PREFIX):
        return MediaFileType.VIDEO

    if mime_type in {
        "application/pdf",
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    }:
        return MediaFileType.DOCUMENT

    return MediaFileType.OTHER


def get_image_dimensions(file_obj) -> tuple[int | None, int | None]:
    try:
        current_position = file_obj.tell()
    except Exception:
        current_position = None

    try:
        image = Image.open(file_obj)
        width, height = image.size
    except Exception:
        width, height = None, None
    finally:
        try:
            if current_position is not None:
                file_obj.seek(current_position)
            else:
                file_obj.seek(0)
        except Exception:
            pass

    return width, height


@transaction.atomic
def create_media_file(*, user, data: dict, request=None) -> MediaFile:
    uploaded_file = data["file"]
    vendor_id = data.get("vendor_id")

    vendor = None

    if vendor_id:
        vendor = Vendor.objects.filter(
            id=vendor_id,
            owner=user,
        ).first()

        if not vendor:
            raise ValidationError("Vendor not found or you are not owner.")

    mime_type = getattr(uploaded_file, "content_type", "") or ""
    file_type = detect_file_type(mime_type)

    width = None
    height = None

    if file_type == MediaFileType.IMAGE:
        width, height = get_image_dimensions(uploaded_file)

    media_file = MediaFile(
        owner=user,
        vendor=vendor,
        file=uploaded_file,
        original_name=getattr(uploaded_file, "name", ""),
        mime_type=mime_type,
        size_bytes=getattr(uploaded_file, "size", 0) or 0,
        file_type=file_type,
        purpose=data.get("purpose"),
        alt_text=data.get("alt_text", ""),
        ordering=data.get("ordering", 0),
        is_public=data.get("is_public", True),
        width=width,
        height=height,
        status=MediaFileStatus.PENDING,
    )
    media_file.full_clean()
    media_file.save()

    create_event_log(
        event_type=EventLogType.MEDIA_UPLOADED,
        actor=user,
        entity_type="media_file",
        entity_id=media_file.id,
        request=request,
        metadata={
            "vendor_id": str(vendor.id) if vendor else "",
            "original_name": media_file.original_name,
            "file_type": media_file.file_type,
            "purpose": media_file.purpose,
        },
    )

    return media_file


@transaction.atomic
def update_media_file(*, media_file: MediaFile, data: dict) -> MediaFile:
    editable_fields = {
        "purpose",
        "alt_text",
        "ordering",
        "is_public",
    }

    for field, value in data.items():
        if field in editable_fields:
            setattr(media_file, field, value)

    media_file.full_clean()
    media_file.save()
    return media_file


@transaction.atomic
def delete_media_file(*, media_file: MediaFile) -> None:
    media_file.file.delete(save=False)
    media_file.delete()


@transaction.atomic
def moderate_media_file(
    *,
    media_file: MediaFile,
    status: str,
    rejection_reason: str = "",
    actor=None,
    request=None,
) -> MediaFile:
    if status not in MediaFileStatus.values:
        raise ValidationError("Invalid media status.")

    old_status = media_file.status

    media_file.status = status

    if status == MediaFileStatus.REJECTED:
        media_file.rejection_reason = rejection_reason
    else:
        media_file.rejection_reason = ""

    media_file.full_clean()
    media_file.save(update_fields=["status", "rejection_reason", "updated_at"])

    if status == MediaFileStatus.APPROVED:
        create_notification(
            user=media_file.owner,
            type=NotificationType.SYSTEM,
            title="Медиа одобрено",
            body=f"Файл {media_file.original_name} опубликован.",
            action_url=f"/business/media/{media_file.id}",
            data={
                "media_file_id": str(media_file.id),
                "old_status": old_status,
                "new_status": status,
            },
        )

    if status == MediaFileStatus.REJECTED:
        create_notification(
            user=media_file.owner,
            type=NotificationType.SYSTEM,
            title="Медиа отклонено",
            body=rejection_reason or f"Файл {media_file.original_name} отклонён.",
            action_url=f"/business/media/{media_file.id}",
            data={
                "media_file_id": str(media_file.id),
                "old_status": old_status,
                "new_status": status,
                "reason": rejection_reason,
            },
        )

    create_event_log(
        event_type=EventLogType.SYSTEM,
        actor=actor,
        entity_type="media_file",
        entity_id=media_file.id,
        request=request,
        metadata={
            "action": "media_moderation",
            "old_status": old_status,
            "new_status": status,
            "rejection_reason": rejection_reason,
        },
    )

    return media_file