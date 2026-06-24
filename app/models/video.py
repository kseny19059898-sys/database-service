from datetime import datetime
from uuid import UUID

from sqlalchemy import BigInteger, Integer, Text, String, Boolean, DateTime, func, Index, ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class Video(Base):
    __tablename__ = "videos"
    __table_args__ = (
        Index("idx_videos_video_id", "video_id"),
        Index("idx_videos_batch", "batch_id"),
        Index("idx_videos_channel", "channel_name"),
        Index("idx_videos_machine", "machine_id"),
        Index("idx_videos_created_at", "created_at"),
        {"schema": "video_ingestion"},
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    batch_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("video_ingestion.batches.id"),
        nullable=False,
    )
    video_id: Mapped[str] = mapped_column(String(20), nullable=False)
    title: Mapped[str | None] = mapped_column(Text, nullable=True)
    views_count: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    views_raw: Mapped[str | None] = mapped_column(String(50), nullable=True)
    channel_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_russian: Mapped[bool] = mapped_column(Boolean, default=False)
    thumbnail_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("video_ingestion.thumbnails.id"),
        nullable=True,
    )
    machine_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("machines.machines.id"),
        nullable=False,
    )
    parsed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
