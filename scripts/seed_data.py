#!/usr/bin/env python3
"""Seed initial data: create a test machine and some sample search queries."""
import asyncio
import os
import sys

# Allow running from the repo root without installing the package
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "db-service-client"))

from db_service_client import DatabaseServiceClient

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")
SERVICE_ID = os.getenv("SEED_SERVICE_ID", "seed-script")
SERVICE_SECRET = os.getenv("SEED_SERVICE_SECRET", "seed-secret")

SAMPLE_QUERIES = [
    "python tutorial for beginners",
    "machine learning explained",
    "docker compose tutorial",
    "postgresql performance tips",
    "fastapi async example",
    "rabbitmq rpc pattern",
    "redis caching strategies",
    "asyncio best practices",
    "alembic migrations guide",
    "pytest fixtures explained",
]


async def main() -> None:
    async with DatabaseServiceClient(RABBITMQ_URL, SERVICE_ID, SERVICE_SECRET) as client:
        # 1. Create a test machine
        print("Creating test machine 'TestMachine-001'...")
        machine_response = await client.create_machine("TestMachine-001")
        print(f"  Created machine: id={machine_response.machine_id}, name={machine_response.name}")

        # 2. Import sample search queries
        print(f"\nImporting {len(SAMPLE_QUERIES)} sample search queries...")
        import_response = await client.import_queries(SAMPLE_QUERIES)
        print(f"  Imported: {import_response.imported} new, {import_response.skipped} skipped")
        print(f"  Total queries in DB: {import_response.total}")

    print("\nSeed completed successfully.")


if __name__ == "__main__":
    asyncio.run(main())
