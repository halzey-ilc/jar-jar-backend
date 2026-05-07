import random
from datetime import timedelta
from typing import Any

from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.authentication.google import verify_google_id_token
from apps.authentication.models import PhoneOTP, PhoneOTPPurpose, SocialAccount, SocialProvider
from apps.authentication.tokens import create_jwt_pair_for_user
from apps.common.validators import normalize_phone, validate_kyrgyz_phone
from apps.users.models import User, UserRole


class OTPRateLimitError(ValidationError):
    pass


class OTPInvalidError(ValidationError):
    pass


def generate_numeric_code(length: int) -> str:
    start = 10 ** (length - 1)
    end = (10**length) - 1
    return str(random.SystemRandom().randint(start, end))


def send_sms(phone: str, message: str) -> None:
    from apps.authentication.tasks import send_sms_otp_task

    try:
        send_sms_otp_task.delay(phone, message)
    except Exception:
        if settings.DEBUG:
            print(f"[SMS FALLBACK DEBUG] phone={phone} message={message}")


def request_phone_otp(
    *,
    phone: str,
    purpose: str = PhoneOTPPurpose.LOGIN,
) -> dict[str, Any]:
    normalized_phone = normalize_phone(phone)
    validate_kyrgyz_phone(normalized_phone)

    now = timezone.now()
    cooldown_from = now - timedelta(seconds=settings.OTP_RESEND_COOLDOWN_SECONDS)
    hour_from = now - timedelta(hours=1)

    recent_exists = PhoneOTP.objects.filter(
        phone=normalized_phone,
        purpose=purpose,
        created_at__gte=cooldown_from,
    ).exists()

    if recent_exists:
        raise OTPRateLimitError(
            f"OTP can be requested once per {settings.OTP_RESEND_COOLDOWN_SECONDS} seconds."
        )

    requests_last_hour = PhoneOTP.objects.filter(
        phone=normalized_phone,
        purpose=purpose,
        created_at__gte=hour_from,
    ).count()

    if requests_last_hour >= settings.OTP_MAX_REQUESTS_PER_HOUR:
        raise OTPRateLimitError("Too many OTP requests. Try again later.")

    code = generate_numeric_code(settings.OTP_CODE_LENGTH)

    PhoneOTP.objects.create(
        phone=normalized_phone,
        purpose=purpose,
        code_hash=make_password(code),
        expires_at=now + timedelta(seconds=settings.OTP_TTL_SECONDS),
    )

    send_sms(
        phone=normalized_phone,
        message=f"jarjar code: {code}",
    )

    response = {
        "phone": normalized_phone,
        "purpose": purpose,
        "expires_in": settings.OTP_TTL_SECONDS,
    }

    if settings.OTP_DEBUG_RETURN_CODE:
        response["debug_code"] = code

    return response


@transaction.atomic
def verify_phone_otp(
    *,
    phone: str,
    code: str,
    purpose: str = PhoneOTPPurpose.LOGIN,
) -> dict[str, Any]:
    normalized_phone = normalize_phone(phone)
    validate_kyrgyz_phone(normalized_phone)

    otp = (
        PhoneOTP.objects.select_for_update()
        .filter(
            phone=normalized_phone,
            purpose=purpose,
            is_used=False,
            expires_at__gt=timezone.now(),
        )
        .order_by("-created_at")
        .first()
    )

    if not otp:
        raise OTPInvalidError("Invalid or expired OTP.")

    if otp.attempts >= settings.OTP_MAX_VERIFY_ATTEMPTS:
        otp.is_used = True
        otp.save(update_fields=["is_used", "updated_at"])
        raise OTPInvalidError("Too many invalid attempts.")

    otp.attempts += 1
    otp.save(update_fields=["attempts", "updated_at"])

    if not check_password(code, otp.code_hash):
        raise OTPInvalidError("Invalid OTP.")

    otp.is_used = True
    otp.save(update_fields=["is_used", "updated_at"])

    user, _ = User.objects.get_or_create(
        phone=normalized_phone,
        defaults={
            "role": UserRole.CLIENT,
            "is_phone_verified": True,
            "is_active": True,
        },
    )

    if not user.is_phone_verified:
        user.mark_phone_verified()

    user.last_login_at = timezone.now()
    user.save(update_fields=["last_login_at", "updated_at"])

    return {
        "user": user,
        "tokens": create_jwt_pair_for_user(user),
    }


@transaction.atomic
def authenticate_with_google(
    *,
    id_token: str,
    account_type: str = UserRole.CLIENT,
) -> dict[str, Any]:
    google_user = verify_google_id_token(id_token)

    provider_user_id = google_user["sub"]
    email = google_user.get("email")
    full_name = google_user.get("name", "")
    avatar_url = google_user.get("picture", "")
    email_verified = bool(google_user.get("email_verified", False))

    social_account = (
        SocialAccount.objects.select_related("user")
        .filter(
            provider=SocialProvider.GOOGLE,
            provider_user_id=provider_user_id,
        )
        .first()
    )

    if social_account:
        user = social_account.user
        _sync_user_google_data(
            user=user,
            email=email,
            full_name=full_name,
            avatar_url=avatar_url,
            email_verified=email_verified,
        )
    else:
        user = _get_or_create_google_user(
            email=email,
            full_name=full_name,
            avatar_url=avatar_url,
            email_verified=email_verified,
            account_type=account_type,
        )

        SocialAccount.objects.create(
            user=user,
            provider=SocialProvider.GOOGLE,
            provider_user_id=provider_user_id,
            email=email,
            full_name=full_name,
            avatar_url=avatar_url,
            extra_data=google_user,
        )

    user.last_login_at = timezone.now()
    user.save(update_fields=["last_login_at", "updated_at"])

    return {
        "user": user,
        "tokens": create_jwt_pair_for_user(user),
    }


def _get_or_create_google_user(
    *,
    email: str,
    full_name: str,
    avatar_url: str,
    email_verified: bool,
    account_type: str,
) -> User:
    user = User.objects.filter(email__iexact=email).first()

    if user:
        _sync_user_google_data(
            user=user,
            email=email,
            full_name=full_name,
            avatar_url=avatar_url,
            email_verified=email_verified,
        )
        return user

    return User.objects.create_user(
        email=email,
        full_name=full_name,
        avatar_url=avatar_url,
        role=account_type,
        is_email_verified=email_verified,
        is_active=True,
    )


def _sync_user_google_data(
    *,
    user: User,
    email: str,
    full_name: str,
    avatar_url: str,
    email_verified: bool,
) -> None:
    changed_fields = []

    if email and not user.email:
        user.email = email.lower()
        changed_fields.append("email")

    if email_verified and not user.is_email_verified:
        user.is_email_verified = True
        changed_fields.append("is_email_verified")

    if full_name and not user.full_name:
        user.full_name = full_name
        changed_fields.append("full_name")

    if avatar_url and not user.avatar_url:
        user.avatar_url = avatar_url
        changed_fields.append("avatar_url")

    if changed_fields:
        changed_fields.append("updated_at")
        user.full_clean()
        user.save(update_fields=changed_fields)