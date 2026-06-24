from datetime import datetime
from uuid import uuid4, UUID

from sqlalchemy import Integer, Text, String, DateTime, func, Index, ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class Batch(Base):
    __tablename__ = "batches"
    __table_args__ = (
        Index("idx_batches_machine_created", "machine_id", "created_at"),
        Index("idx_batches_source", "source_type", "source_video_id"),
        {"schema": "video_ingestion"},
    )

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    machine_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("machines.machines.id"),
        nullable=False,
    )
    source_type: Mapped[str] = mapped_column(String(20), nullable=False)
    source_video_id: Mapped[str | None] = mapped_column(String(50), nullable=True)
    search_query: Mapped[str | None] = mapped_column(Text, nullable=True)
    videos_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
