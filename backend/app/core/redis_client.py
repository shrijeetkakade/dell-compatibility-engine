# ═══════════════════════════════════════════════════════════
# Dell Compatibility Engine — Redis Cache Manager
# ═══════════════════════════════════════════════════════════

from __future__ import annotations

import json
from typing import Any

import redis.asyncio as aioredis
import structlog

from app.core.config import get_settings

logger = structlog.get_logger()
settings = get_settings()

_redis: aioredis.Redis | None = None


async def get_redis() -> aioredis.Redis:
    """Get or create Redis async client singleton."""
    global _redis
    if _redis is None:
        _redis = aioredis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True,
            max_connections=20,
        )
        await _redis.ping()
        logger.info("redis_connected", url=settings.redis_url.split("@")[-1])
    return _redis


async def close_redis() -> None:
    """Close Redis connection."""
    global _redis
    if _redis is not None:
        await _redis.close()
        _redis = None
        logger.info("redis_disconnected")


async def cache_get(key: str) -> Any | None:
    """Get a value from cache."""
    client = await get_redis()
    value = await client.get(key)
    if value:
        try:
            return json.loads(value)
        except (json.JSONDecodeError, TypeError):
            return value
    return None


async def cache_set(key: str, value: Any, ttl: int | None = None) -> None:
    """Set a value in cache."""
    client = await get_redis()
    serialized = json.dumps(value) if not isinstance(value, str) else value
    await client.set(key, serialized, ex=ttl or settings.redis_ttl)


async def cache_delete(key: str) -> None:
    """Delete a key from cache."""
    client = await get_redis()
    await client.delete(key)


async def cache_invalidate_pattern(pattern: str) -> None:
    """Delete all keys matching a pattern."""
    client = await get_redis()
    cursor = 0
    while True:
        cursor, keys = await client.scan(cursor=cursor, match=pattern, count=100)
        if keys:
            await client.delete(*keys)
        if cursor == 0:
            break
