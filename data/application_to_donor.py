from datetime import datetime, timezone
from sqlalchemy import String, DateTime, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from .db_session import SqlAlchemyBase


class Application_to_donor(SqlAlchemyBase):
    """Связь между заявкой на донорство и донором"""
    __tablename__ = "applications_to_donors"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    application_id: Mapped[int] = mapped_column(Integer, ForeignKey("applications.id"), nullable=False)
    donor_id: Mapped[int] = mapped_column(Integer, ForeignKey("donors.id"), nullable=False)
    status: Mapped[str] = mapped_column(String(128), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

