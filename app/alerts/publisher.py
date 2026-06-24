import time

from faststream.rabbit import RabbitExchange, ExchangeType

from app.broker.rabbit import broker

alerts_exchange = RabbitExchange("admin.alerts", type=ExchangeType.TOPIC, durable=True)


async def publish_alert(level: str, message: str, details: dict = None):
    """Publish critical event to admin.alerts exchange"""
    try:
        payload = {
            "service": "database",
            "level": level,
            "message": message,
            "details": details or {},
            "timestamp": int(time.time()),
        }
        await broker.publish(
            payload,
            exchange=alerts_exchange,
            routing_key=f"alert.database.{level}",
        )
    except Exception:
        pass  # Don't crash on alert failure
