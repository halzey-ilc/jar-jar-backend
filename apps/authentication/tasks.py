from celery import shared_task
from django.conf import settings


@shared_task(
    name="authentication.send_sms_otp",
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def send_sms_otp_task(phone: str, message: str) -> bool:
    """
    TODO production:
    подключить реальный SMS provider:
    - NurTelecom / Beeline / Megacom gateway
    - или SMSC / Twilio-like provider
    - или локальный KG SMS агрегатор
    """

    if settings.DEBUG:
        print(f"[CELERY SMS DEBUG] phone={phone} message={message}")

    return True