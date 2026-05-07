from apps.analytics.models import EventLog, EventLogType


def get_client_ip(request) -> str | None:
    if not request:
        return None

    forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")

    if forwarded_for:
        return forwarded_for.split(",")[0].strip()

    return request.META.get("REMOTE_ADDR")


def create_event_log(
    *,
    event_type: str = EventLogType.SYSTEM,
    actor=None,
    entity_type: str = "",
    entity_id: str = "",
    request=None,
    metadata: dict | None = None,
) -> EventLog:
    return EventLog.objects.create(
        actor=actor if actor and actor.is_authenticated else None,
        event_type=event_type,
        entity_type=entity_type,
        entity_id=str(entity_id) if entity_id else "",
        user_ip=get_client_ip(request),
        user_agent=request.META.get("HTTP_USER_AGENT", "") if request else "",
        path=request.path if request else "",
        method=request.method if request else "",
        metadata=metadata or {},
    )