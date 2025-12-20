from datetime import datetime, timezone
from sqlalchemy import String, DateTime, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from .db_session import SqlAlchemyBase


class Application(SqlAlchemyBase):
    """Заявка на донорство, создается врачом - слоты для доноров"""
    __tablename__ = "applications"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    status: Mapped[str] = mapped_column(String(128), nullable=False)
    place_id: Mapped[int] = mapped_column(Integer, ForeignKey("places.id"), nullable=False)
    date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    type: Mapped[str] = mapped_column(String(128), nullable=False) # плазма, кровь,плазма+кровь
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

