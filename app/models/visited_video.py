from datetime import datetime

from sqlalchemy import Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class VisitedVideo(Base):
    __tablename__ = "visited_videos"
    __table_args__ = {"schema": "video_ingestion"}

    video_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    visited_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    machine_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("machines.machines.id"),
        nullable=True,
    )
