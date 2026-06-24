from app.broker.rabbit import broker


def include_routers(broker):
    """Import all handlers to register their @broker.subscriber decorators."""
    from app.handlers import videos_handler, machines_handler, search_queries_handler
    from app.dlq import handler as dlq_handler
