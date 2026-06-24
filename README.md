# Database Service

A centralized database access service that provides a single point of entry for all database operations via RabbitMQ RPC messaging. Other microservices communicate with the database exclusively through this service, ensuring consistent access control, connection pooling, and query auditing.

## What it does

- Exposes 21 database actions across 3 domains (videos, machines, search queries) via RabbitMQ RPC queues
- Authenticates callers using per-service secrets
- Uses PostgreSQL for persistent storage with 4 schemas: `video_ingestion`, `machines`, `search_queries`, `system`
- Uses Redis for caching frequently accessed data
- Routes failed messages to a dead-letter queue (`db.dlq`) for inspection and retry

## Quick start

1. Start infrastructure:

```bash
cd infrastructure
docker-compose up -d
```

2. Copy and configure environment:

```bash
cp .env.example .env
```

3. Run the service:

```bash
python -m app.main
```

## RPC Queues

| Queue | Domain | Actions |
|---|---|---|
| `db.rpc.videos` | Video ingestion | 7 actions (create, get, update, delete, list, bulk_upsert, get_stats) |
| `db.rpc.machines` | Machine management | 7 actions (create, get, update, delete, list, set_status, get_active) |
| `db.rpc.search_queries` | Search queries | 7 actions (create, get, update, delete, list, mark_processed, get_pending) |

## Message format

Each RPC request must include:

```json
{
  "action": "<action_name>",
  "service_id": "<caller_service_id>",
  "secret": "<caller_secret>",
  "payload": { ... }
}
```

Responses follow:

```json
{
  "success": true,
  "data": { ... },
  "error": null
}
```

## Infrastructure

- PostgreSQL 15 — primary data store (port 5432)
- Redis 7 — caching layer (port 6379)
- RabbitMQ 3 with management UI at http://localhost:15672 (port 5672)
