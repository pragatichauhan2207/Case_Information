"""Redis cache for repeated searches. Search works without it."""

import hashlib
import json
import logging
import time

import redis

from app.config import REDIS_URL

log = logging.getLogger(__name__)

EXPIRY_SECONDS = 300
PAUSE_SECONDS = 30  # after a failure, do not try Redis again for a while

_client: redis.Redis | None = None
_paused_until = 0.0


def _redis() -> redis.Redis | None:
    global _client
    if time.monotonic() < _paused_until:
        return None
    if _client is None:
        _client = redis.Redis.from_url(
            REDIS_URL, socket_connect_timeout=0.2, socket_timeout=0.2
        )
    return _client


def _pause(error: Exception) -> None:
    global _paused_until
    _paused_until = time.monotonic() + PAUSE_SECONDS
    log.warning("Redis is not available, searching without cache: %s", error)


def make_key(kind: str, text: str, court: str | None, year: int | None, page: int) -> str:
    raw = json.dumps([kind, text, court, year, page])
    return "search:" + hashlib.sha1(raw.encode()).hexdigest()


def get(key: str) -> dict | None:
    client = _redis()
    if client is None:
        return None
    try:
        value = client.get(key)
    except redis.RedisError as error:
        _pause(error)
        return None
    return json.loads(value) if value else None


def put(key: str, value: dict) -> None:
    client = _redis()
    if client is None:
        return
    try:
        client.set(key, json.dumps(value), ex=EXPIRY_SECONDS)
    except redis.RedisError as error:
        _pause(error)
