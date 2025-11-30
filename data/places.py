from datetime import datetime, timezone
from sqlalchemy import String, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List

from .db_session import SqlAlchemyBase


class Place(SqlAlchemyBase):
    """Место донации"""
    __tablename__ = "places"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    address: Mapped[str] = mapped_column(String(128), nullable=False)
    city: Mapped[str] = mapped_column(String(128), nullable=False)
    
    # Relationship для доступа к врачам этого места
    doctors: Mapped[List["Doctor"]] = relationship("Doctor", back_populates="place")
