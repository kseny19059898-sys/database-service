"""
Locust load-test scenario for Database Service.

The Database Service communicates exclusively over RabbitMQ (AMQP), so this
file uses a custom Locust client built on top of pika instead of HTTP.

Target throughput: 1 000 batches / second across all workers.

Run (single process):
    locust -f tests/load/locustfile.py --headless -u 50 -r 10 --run-time 60s \
           --host amqp://guest:guest@localhost:5672/

Run (distributed):
    # master
    locust -f tests/load/locustfile.py --master --host amqp://guest:guest@localhost:5672/
    # worker(s)
    locust -f tests/load/locustfile.py --worker --master-host <master-ip>
"""
from __future__ import annotations

import json
import time
import uuid
from typing import Any

import pika
from locust import User, between, events, task
from locust.exception import RescheduleTask


# ---------------------------------------------------------------------------
# AMQP RPC client
# ---------------------------------------------------------------------------

class AmqpRpcClient:
    """
    Minimal synchronous AMQP RPC client for Locust.

    Publishes a message to a queue with a reply-to address and waits for a
    response on an exclusive callback queue.  Each instance owns one channel
    and one blocking connection; Locust users are single-threaded so this is safe.
    """

    RESPONSE_TIMEOUT = 5  # seconds

    def __init__(self, amqp_url: str) -> None:
        params = pika.URLParameters(amqp_url)
        self._conn = pika.BlockingConnection(params)
        self._channel = self._conn.channel()

        # Exclusive reply queue
        result = self._channel.queue_declare(queue="", exclusive=True)
        self.callback_queue: str = result.method.queue
        self._channel.basic_consume(
            queue=self.callback_queue,
            on_message_callback=self._on_response,
            auto_ack=True,
        )

        self._response: dict | None = None
        self._corr_id: str | None = None

    def _on_response(self, ch, method, props, body: bytes) -> None:
        if props.correlation_id == self._corr_id:
            self._response = json.loads(body)

    def call(
        self,
        queue: str,
        action: str,
        payload: dict[str, Any],
        service_id: str,
        service_secret: str,
    ) -> dict:
        """Publish an RPC request and block until a response arrives."""
        self._response = None
        self._corr_id = str(uuid.uuid4())

        message = {
            "request_id": self._corr_id,
            "caller_service": service_id,
            "caller_instance": "locust-load-test",
            "action": action,
            "payload": payload,
            "timeout_ms": self.RESPONSE_TIMEOUT * 1000,
        }

        self._channel.basic_publish(
            exchange="",
            routing_key=queue,
            body=json.dumps(message),
            properties=pika.BasicProperties(
                reply_to=self.callback_queue,
                correlation_id=self._corr_id,
                headers={
                    "x-service-id": service_id,
                    "x-service-secret": service_secret,
                },
                content_type="application/json",
            ),
        )

        deadline = time.monotonic() + self.RESPONSE_TIMEOUT
        while self._response is None and time.monotonic() < deadline:
            self._conn.process_data_events(time_limit=0.1)

        if self._response is None:
            raise TimeoutError(f"No response from {queue}/{action} within {self.RESPONSE_TIMEOUT}s")
        return self._response

    def close(self) -> None:
        try:
            self._conn.close()
        except Exception:
            pass


# ---------------------------------------------------------------------------
# Locust environment constants
# ---------------------------------------------------------------------------

# Override via environment variables before starting Locust if needed.
import os

VIDEOS_QUEUE = os.getenv("DB_SVC_VIDEOS_QUEUE", "db.rpc.videos")
MACHINES_QUEUE = os.getenv("DB_SVC_MACHINES_QUEUE", "db.rpc.machines")

# Credentials must match the service_secrets configured in the target service.
SERVICE_ID = os.getenv("LOAD_TEST_SERVICE_ID", "video-ingestion")
SERVICE_SECRET = os.getenv("LOAD_TEST_SERVICE_SECRET", "changeme")

MACHINE_ID = int(os.getenv("LOAD_TEST_MACHINE_ID", "1"))


# ---------------------------------------------------------------------------
# Sample payloads
# ---------------------------------------------------------------------------

def _insert_batch_payload() -> dict:
    return {
        "batch_metadata": {
            "machine_id": MACHINE_ID,
            "source_type": "recommendation",
            "source_video_id": "dQw4w9WgXcQ",
            "search_query": None,
            "parsed_at": None,
        },
        "videos": [
            {
                "video_id": f"vid{uuid.uuid4().hex[:11]}",
                "title": "Load test video",
                "views_count": 1000,
                "views_raw": "1K views",
                "channel_name": "LoadTestChannel",
                "is_russian": False,
                "thumbnail_url": None,
            }
        ],
    }


def _heartbeat_payload() -> dict:
    return {"machine_id": MACHINE_ID}


# ---------------------------------------------------------------------------
# DatabaseServiceUser
# ---------------------------------------------------------------------------

class DatabaseServiceUser(User):
    """
    Simulates a typical Database Service client.

    Task weights approximate expected production traffic:
      70% — insert_videos_batch  (heaviest write path)
      15% — heartbeat            (lightweight update)
      15% — lock_next            (search-query consumer)

    wait_time is intentionally very short to reach 1 000 req/s with ~50 users.
    """

    wait_time = between(0.001, 0.01)

    # Override with the AMQP URL passed as --host to locust
    host: str = "amqp://guest:guest@localhost:5672/"

    def on_start(self) -> None:
        """Called once per simulated user on startup."""
        self._client = AmqpRpcClient(self.host or "amqp://guest:guest@localhost:5672/")

    def on_stop(self) -> None:
        """Clean up the AMQP connection when the user stops."""
        if hasattr(self, "_client"):
            self._client.close()

    # ------------------------------------------------------------------
    # Tasks
    # ------------------------------------------------------------------

    @task(7)
    def insert_batch(self) -> None:
        """Insert a single-video batch (70 % of all requests)."""
        start = time.perf_counter()
        name = f"{VIDEOS_QUEUE}/insert_videos_batch"
        try:
            response = self._client.call(
                queue=VIDEOS_QUEUE,
                action="insert_videos_batch",
                payload=_insert_batch_payload(),
                service_id=SERVICE_ID,
                service_secret=SERVICE_SECRET,
            )
            elapsed_ms = int((time.perf_counter() - start) * 1000)
            success = response.get("status") == "success"
            self.environment.events.request.fire(
                request_type="AMQP",
                name=name,
                response_time=elapsed_ms,
                response_length=0,
                exception=None if success else Exception(response.get("error", {}).get("message", "error")),
            )
        except Exception as exc:
            elapsed_ms = int((time.perf_counter() - start) * 1000)
            self.environment.events.request.fire(
                request_type="AMQP",
                name=name,
                response_time=elapsed_ms,
                response_length=0,
                exception=exc,
            )

    @task(1)
    def lock_next(self) -> None:
        """Lock the next pending search query (15 % of all requests)."""
        start = time.perf_counter()
        name = f"{MACHINES_QUEUE}/lock_next"
        try:
            # lock_next lives on the search-queries queue; reuse the machines
            # queue constant for machines heartbeat and add a dedicated one below.
            from app.config import settings as _s  # noqa: F401 — only for queue name reference
            sq_queue = os.getenv("DB_SVC_SQ_QUEUE", "db.rpc.search_queries")
            response = self._client.call(
                queue=sq_queue,
                action="lock_next",
                payload={"machine_id": MACHINE_ID},
                service_id=os.getenv("LOAD_TEST_SQ_SERVICE_ID", "search-query"),
                service_secret=os.getenv("LOAD_TEST_SQ_SECRET", "changeme-sq"),
            )
            elapsed_ms = int((time.perf_counter() - start) * 1000)
            success = response.get("status") == "success"
            self.environment.events.request.fire(
                request_type="AMQP",
                name="db.rpc.search_queries/lock_next",
                response_time=elapsed_ms,
                response_length=0,
                exception=None if success else Exception(str(response.get("error"))),
            )
        except Exception as exc:
            elapsed_ms = int((time.perf_counter() - start) * 1000)
            self.environment.events.request.fire(
                request_type="AMQP",
                name="db.rpc.search_queries/lock_next",
                response_time=elapsed_ms,
                response_length=0,
                exception=exc,
            )

    @task(2)
    def heartbeat(self) -> None:
        """Send a heartbeat (15 % of all requests)."""
        start = time.perf_counter()
        name = f"{MACHINES_QUEUE}/heartbeat"
        try:
            response = self._client.call(
                queue=MACHINES_QUEUE,
                action="heartbeat",
                payload=_heartbeat_payload(),
                service_id=os.getenv("LOAD_TEST_MM_SERVICE_ID", "machine-manager"),
                service_secret=os.getenv("LOAD_TEST_MM_SECRET", "changeme-mm"),
            )
            elapsed_ms = int((time.perf_counter() - start) * 1000)
            success = response.get("status") == "success"
            self.environment.events.request.fire(
                request_type="AMQP",
                name=name,
                response_time=elapsed_ms,
                response_length=0,
                exception=None if success else Exception(str(response.get("error"))),
            )
        except Exception as exc:
            elapsed_ms = int((time.perf_counter() - start) * 1000)
            self.environment.events.request.fire(
                request_type="AMQP",
                name=name,
                response_time=elapsed_ms,
                response_length=0,
                exception=exc,
            )
