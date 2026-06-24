from faststream.rabbit import RabbitQueue, RabbitExchange

from app.broker.rabbit import broker
from app.core.logging import get_logger

logger = get_logger(__name__)

dlq_queue = RabbitQueue("db.dlq", durable=True)


@broker.subscriber(dlq_queue)
async def handle_dlq_message(msg: dict):
    """Handle dead-lettered messages: log, alert, schedule retry"""
    logger.error(f"DLQ message received: {msg}")

    # Publish alert
    from app.alerts.publisher import publish_alert
    await publish_alert(
        level="warning",
        message=f"DLQ message: {msg.get('action', 'unknown')}",
        details=msg,
    )

    # Schedule retry via TTL + DLX pattern
    # Re-publish to db.retry.delayed queue which TTLs back to original queue
    # Implementation: determine original queue from message metadata
