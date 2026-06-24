from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func

from app.models.machine import Machine
from app.core.retry import retry


class MachinesRepo:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    @retry(max_attempts=3, backoff_base=0.1)
    async def create(self, name: str, api_key: str) -> Machine:
        """Create and return a new Machine."""
        machine = Machine(name=name, api_key=api_key)
        self.session.add(machine)
        await self.session.flush()
        await self.session.refresh(machine)
        return machine

    @retry(max_attempts=3, backoff_base=0.1)
    async def get_by_id(self, machine_id: int) -> Machine | None:
        """Return Machine by primary key, or None."""
        result = await self.session.execute(
            select(Machine).where(Machine.id == machine_id)
        )
        return result.scalar_one_or_none()

    @retry(max_attempts=3, backoff_base=0.1)
    async def get_by_api_key(self, api_key: str) -> Machine | None:
        """Return Machine by api_key, or None."""
        result = await self.session.execute(
            select(Machine).where(Machine.api_key == api_key)
        )
        return result.scalar_one_or_none()

    @retry(max_attempts=3, backoff_base=0.1)
    async def list_all(self, limit: int, offset: int) -> tuple[list[Machine], int]:
        """Return (machines, total_count) with pagination."""
        total_result = await self.session.execute(
            select(func.count()).select_from(Machine)
        )
        total = total_result.scalar_one()

        machines_result = await self.session.execute(
            select(Machine).order_by(Machine.id).limit(limit).offset(offset)
        )
        machines = list(machines_result.scalars().all())
        return machines, total

    @retry(max_attempts=3, backoff_base=0.1)
    async def update(self, machine_id: int, is_active: bool) -> bool:
        """Update is_active flag. Return True if a row was updated."""
        result = await self.session.execute(
            update(Machine)
            .where(Machine.id == machine_id)
            .values(is_active=is_active)
        )
        return result.rowcount == 1

    @retry(max_attempts=3, backoff_base=0.1)
    async def update_heartbeat(self, machine_id: int) -> bool:
        """Set last_seen_at = NOW(). Return True if a row was updated."""
        result = await self.session.execute(
            update(Machine)
            .where(Machine.id == machine_id)
            .values(last_seen_at=func.now())
        )
        return result.rowcount == 1

    @retry(max_attempts=3, backoff_base=0.1)
    async def increment_stats(
        self, machine_id: int, videos: int, queries: int
    ) -> bool:
        """Atomically increment total_videos_uploaded and total_queries_processed."""
        result = await self.session.execute(
            update(Machine)
            .where(Machine.id == machine_id)
            .values(
                total_videos_uploaded=Machine.total_videos_uploaded + videos,
                total_queries_processed=Machine.total_queries_processed + queries,
            )
        )
        return result.rowcount == 1
