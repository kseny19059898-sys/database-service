# Load Tests — Database Service

The load tests use [Locust](https://locust.io/) with a custom AMQP client built
on [pika](https://pika.readthedocs.io/) because the Database Service exposes no
HTTP interface — all traffic flows through RabbitMQ RPC queues.

## Prerequisites

```bash
pip install locust pika
```

A running RabbitMQ and Postgres instance is required (use
`infrastructure/docker-compose.yml`):

```bash
docker compose -f infrastructure/docker-compose.yml up -d
```

## Environment variables

| Variable | Default | Description |
|---|---|---|
| `DB_SVC_VIDEOS_QUEUE` | `db.rpc.videos` | Videos RPC queue name |
| `DB_SVC_MACHINES_QUEUE` | `db.rpc.machines` | Machines RPC queue name |
| `DB_SVC_SQ_QUEUE` | `db.rpc.search_queries` | Search-queries RPC queue |
| `LOAD_TEST_SERVICE_ID` | `video-ingestion` | Service ID for insert_batch calls |
| `LOAD_TEST_SERVICE_SECRET` | `changeme` | Secret for insert_batch calls |
| `LOAD_TEST_MM_SERVICE_ID` | `machine-manager` | Service ID for heartbeat calls |
| `LOAD_TEST_MM_SECRET` | `changeme-mm` | Secret for heartbeat calls |
| `LOAD_TEST_SQ_SERVICE_ID` | `search-query` | Service ID for lock_next calls |
| `LOAD_TEST_SQ_SECRET` | `changeme-sq` | Secret for lock_next calls |
| `LOAD_TEST_MACHINE_ID` | `1` | Machine ID used in payloads |

## Running (headless — no browser UI)

```bash
# Single worker, 50 concurrent users, ramp 10 users/s, run 60 s
locust -f tests/load/locustfile.py \
       --headless \
       -u 50 -r 10 --run-time 60s \
       --host amqp://guest:guest@localhost:5672/
```

To reach 1 000 batches/second you will typically need 100-200 users depending
on service latency.  Adjust `-u` and the `wait_time` range in `locustfile.py`
accordingly.

## Running with the web UI

```bash
locust -f tests/load/locustfile.py \
       --host amqp://guest:guest@localhost:5672/
# Open http://localhost:8089 in your browser
```

## Distributed mode

```bash
# On the master node
locust -f tests/load/locustfile.py --master \
       --host amqp://guest:guest@localhost:5672/

# On each worker node
locust -f tests/load/locustfile.py --worker \
       --master-host <master-ip>
```

## Task distribution

| Task | Weight | Percentage |
|---|---|---|
| `insert_videos_batch` | 7 | ~70 % |
| `heartbeat` | 2 | ~20 % |
| `lock_next` | 1 | ~10 % |

## Interpreting results

Locust reports request statistics grouped by the `name` field:

- `db.rpc.videos/insert_videos_batch`
- `db.rpc.machines/heartbeat`
- `db.rpc.search_queries/lock_next`

A healthy run at 1 000 RPS should show p95 latency below 50 ms for heartbeat
and below 200 ms for insert_batch (dominated by Postgres write latency).
