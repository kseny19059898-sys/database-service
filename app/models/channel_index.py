from datetime import datetime

from sqlalchemy import Integer, String, Boolean, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class ChannelIndex(Base):
    __tablename__ = "channel_index"
    __table_args__ = {"schema": "video_ingestion"}

    channel_name: Mapped[str] = mapped_column(String(255), primary_key=True)
    total_videos_count: Mapped[int] = mapped_column(Integer, default=0)
    is_russian: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    first_seen_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
