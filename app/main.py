import asyncio

from faststream import FastStream

from app.broker.rabbit import broker
from app.cache.redis_client import close_redis, init_redis
from app.config import settings
from app.core.logging import get_logger
from app.database.session import init_db
from app.handlers.router import include_routers
from app.health.publisher import start_health_publisher

logger = get_logger(__name__)

app = FastStream(broker)


@app.on_startup
async def startup() -> None:
    logger.info("Starting Database Service...")
    await init_db()
    await init_redis()
    include_routers(broker)
    asyncio.create_task(start_health_publisher())
    logger.info("Database Service started")


@app.on_shutdown
async def shutdown() -> None:
    await close_redis()
    logger.info("Database Service stopped")


if __name__ == "__main__":
    asyncio.run(app.run())
