from datetime import datetime, timezone
from sqlalchemy import DateTime, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from .db_session import SqlAlchemyBase


class TelegramBridge(SqlAlchemyBase):
    __tablename__ = "telegram_bridge"

    telegram_id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    donor_id: Mapped[int] = mapped_column(Integer, ForeignKey("donors.id"), unique=True, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)