from datetime import datetime, timezone
from sqlalchemy import DateTime, Integer, ForeignKey, PrimaryKeyConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .db_session import SqlAlchemyBase


class PlacesToDoctors(SqlAlchemyBase):
    """Связь между местом донации и врачом"""
    __tablename__ = "places_to_doctors"
    __table_args__ = (
        PrimaryKeyConstraint('place_id', 'doctor_id'),
    )

    place_id: Mapped[int] = mapped_column(Integer, ForeignKey("places.id"), nullable=False)
    doctor_id: Mapped[int] = mapped_column(Integer, ForeignKey("doctors.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)