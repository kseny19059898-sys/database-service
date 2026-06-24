from datetime import datetime

from sqlalchemy import Integer, String, DateTime, func, Index, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class SearchQuery(Base):
    __tablename__ = "search_queries"
    __table_args__ = (
        Index("idx_queries_status", "status"),
        Index("idx_queries_locked_at", "locked_at"),
        {"schema": "search_queries"},
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    query: Mapped[str] = mapped_column(String(500), unique=True, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="pending")
    locked_by_machine_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("machines.machines.id"),
        nullable=True,
    )
    locked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    priority: Mapped[int] = mapped_column(Integer, default=0)
