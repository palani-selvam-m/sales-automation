"""arq Redis pool helpers for enqueuing jobs from the API process."""
from __future__ import annotations

from arq import create_pool
from arq.connections import ArqRedis, RedisSettings

from app.core.config import settings


def redis_settings() -> RedisSettings:
    return RedisSettings.from_dsn(settings.redis_url)


async def get_arq_pool() -> ArqRedis:
    """Create an arq Redis pool for enqueuing jobs.

    Callers (FastAPI dependencies) are responsible for closing the pool, or it
    can be held for the app lifetime via lifespan.
    """
    return await create_pool(redis_settings())
