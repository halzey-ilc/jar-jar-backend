import re

from django.core.exceptions import ValidationError


KYRGYZ_PHONE_REGEX = re.compile(r"^\+996\d{9}$")


def normalize_phone(phone: str) -> str:
    raw = str(phone or "").strip()
    cleaned = re.sub(r"[^\d+]", "", raw)

    if cleaned.startswith("996") and len(cleaned) == 12:
        cleaned = f"+{cleaned}"

    if cleaned.startswith("0") and len(cleaned) == 10:
        cleaned = f"+996{cleaned[1:]}"

    if not cleaned.startswith("+"):
        cleaned = f"+{cleaned}"

    return cleaned


def validate_kyrgyz_phone(phone: str) -> None:
    normalized = normalize_phone(phone)

    if not KYRGYZ_PHONE_REGEX.match(normalized):
        raise ValidationError("Phone must be in format +996XXXXXXXXX.")