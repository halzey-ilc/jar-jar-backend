from functools import lru_cache

import redis
from django.conf import settings


@lru_cache
def get_redis_client() -> redis.Redis:
    return redis.from_url(
        settings.REDIS_URL,
        decode_responses=True,
        socket_connect_timeout=3,
        socket_timeout=3,
    )


def redis_ping() -> bool:
    try:
        return bool(get_redis_client().ping())
    except redis.RedisError:
        return False