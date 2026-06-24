import httpx
from sqlalchemy import text

from app.database.session import engine
from app.cache.redis_client import get_redis
from app.config import settings


async def check_postgres() -> str:
    try:
        async with engine.begin() as conn:
            await conn.execute(text("SELECT 1"))
        return "connected"
    except Exception:
        return "error"


async def check_redis() -> str:
    redis = get_redis()
    if not redis:
        return "error"
    try:
        await redis.ping()
        return "connected"
    except Exception:
        return "error"


async def get_queue_sizes() -> dict:
    """Query RabbitMQ Management API for queue sizes"""
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{settings.rabbitmq_mgmt_url}/api/queues/%2F",
                auth=(settings.rabbitmq_mgmt_user, settings.rabbitmq_mgmt_password),
                timeout=5.0,
            )
            queues = resp.json()
            result = {}
            for q in queues:
                name = q.get("name", "")
                if name in ("db.rpc.videos", "db.rpc.machines", "db.rpc.search_queries"):
                    result[name] = q.get("messages", 0)
            return result
    except Exception:
        return {
            "db.rpc.videos": -1,
            "db.rpc.machines": -1,
            "db.rpc.search_queries": -1,
        }
