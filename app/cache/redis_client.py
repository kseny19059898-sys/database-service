from redis.asyncio import Redis
from app.config import settings

_redis: Redis | None = None


async def init_redis():
    global _redis
    _redis = Redis.from_url(settings.redis_url, decode_responses=True)


async def close_redis():
    if _redis:
        await _redis.aclose()


def get_redis() -> Redis | None:
    return _redis


class CacheManager:
    def __init__(self, redis: Redis | None):
        self.redis = redis

    async def get(self, key: str) -> str | None:
        if not self.redis:
            return None
        try:
            return await self.redis.get(key)
        except Exception:
            return None

    async def set(self, key: str, value: str, ttl: int) -> None:
        if not self.redis:
            return
        try:
            await self.redis.setex(key, ttl, value)
        except Exception:
            pass

    async def delete(self, key: str) -> None:
        if not self.redis:
            return
        try:
            await self.redis.delete(key)
        except Exception:
            pass

    async def delete_pattern(self, pattern: str) -> None:
        if not self.redis:
            return
        try:
            keys = await self.redis.keys(pattern)
            if keys:
                await self.redis.delete(*keys)
        except Exception:
            pass


def get_cache() -> CacheManager:
    return CacheManager(get_redis())
