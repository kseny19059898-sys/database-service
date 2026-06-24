# Database Service — Architecture

## 1. Overview

The Database Service is the single authoritative gateway to PostgreSQL for the entire platform. No other service connects to the database directly. This centralises schema ownership, connection pooling, query validation, and access control in one place, making it straightforward to reason about data consistency and to evolve the schema without coordinating across multiple consumers.

The service exposes its API exclusively over AMQP (RabbitMQ) using an RPC pattern. Callers publish a JSON message to a domain-specific queue (`db.rpc.videos`, `db.rpc.machines`, `db.rpc.search_queries`) and wait on an auto-generated reply queue. Authentication is enforced via per-service shared secrets passed in AMQP message headers. A Redis layer provides short-lived caching for read-heavy paths such as `get_existing_video_ids`.

## 2. Request Lifecycle

1. **Caller** creates an `RPCRequest` envelope (`request_id`, `action`, `payload`) and publishes it to the relevant RabbitMQ queue with `x-service-id` / `x-service-secret` headers.
2. **Handler** receives the message. The `AuthMiddleware` validates the secret; unknown or invalid callers receive an `AUTHENTICATION_ERROR` response immediately.
3. The handler resolves the `action` string to an internal repository method (e.g. `insert_videos_batch` → `VideoRepository.insert_batch`).
4. The repository executes the query inside an `asyncpg` connection pool transaction. On success it builds an `RPCResponse` with `status: success` and the returned data.
5. The response is published back to the caller's reply queue. The caller's `DatabaseServiceClient` deserialises the envelope and either returns the typed result or raises a typed exception (`ValidationError`, `ForbiddenError`, etc.).

The entire round-trip target is < 50 ms for simple reads and < 200 ms for bulk inserts under normal load.

## 3. Failure Handling

**Database unavailability** — SQLAlchemy's async engine retries the connection on startup (`init_db` with retry loop). If the pool is exhausted at runtime, the handler returns `SERVICE_DEGRADED` so callers can back off without crashing.

**Message timeouts** — Each RPC message carries a `timeout_ms` field. If processing exceeds the timeout, the handler drops the result and logs a warning; the caller's client raises `TimeoutError` after `rpc_timeout` seconds on the AMQP reply.

**Dead-letter queue (DLQ)** — Messages that cannot be parsed or routed (malformed JSON, unknown action) are forwarded to `db.dlq` for manual inspection instead of being silently dropped.

**Stale query locks** — The `unlock_stale_queries` action (called by a periodic task) releases search-query locks held longer than a configurable threshold (default 2 hours), preventing permanent lock-out if a consumer crashes mid-processing.

**Health reporting** — A background coroutine (`start_health_publisher`) publishes a heartbeat to `db.health` every 30 seconds so the broader platform can detect service loss and pause dependent workloads.
