import asyncio
import time

from faststream.rabbit import RabbitExchange, ExchangeType

from app.broker.rabbit import broker
from app.health.checker import check_postgres, check_redis, get_queue_sizes

_start_time = time.time()


async def start_health_publisher():
    """Publish health status every 10 seconds to exchange 'health' with routing key 'service.database'"""
    health_exchange = RabbitExchange("health", type=ExchangeType.TOPIC, durable=True)

    while True:
        try:
            postgres_status = await check_postgres()
            redis_status = await check_redis()
            queue_sizes = await get_queue_sizes()

            overall = "healthy"
            if postgres_status == "error":
                overall = "down"
            elif redis_status == "error":
                overall = "degraded"

            payload = {
                "service": "database",
                "status": overall,
                "postgres": postgres_status,
                "redis": redis_status,
                "queue_sizes": queue_sizes,
                "uptime_seconds": int(time.time() - _start_time),
                "timestamp": int(time.time()),
            }

            await broker.publish(
                payload,
                exchange=health_exchange,
                routing_key="service.database",
            )
        except Exception:
            pass  # Don't crash the health publisher

        await asyncio.sleep(10)
