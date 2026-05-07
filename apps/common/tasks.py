from celery import shared_task

from apps.common.redis_client import redis_ping


@shared_task(name="common.celery_healthcheck")
def celery_healthcheck() -> dict:
    return {
        "status": "ok",
        "redis": redis_ping(),
    }