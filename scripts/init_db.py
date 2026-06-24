#!/usr/bin/env python3
"""Initialize database schemas. Run once after Docker Compose starts."""
import asyncio
import asyncpg
import os

async def main():
    conn = await asyncpg.connect(os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/youtube_parser").replace("postgresql+asyncpg", "postgresql"))

    schemas = ["video_ingestion", "machines", "search_queries", "system"]
    for schema in schemas:
        await conn.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")

    print("Schemas created:", schemas)
    await conn.close()

if __name__ == "__main__":
    asyncio.run(main())
