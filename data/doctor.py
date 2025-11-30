from datetime import datetime, timezone
from sqlalchemy import String, DateTime, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from werkzeug.security import generate_password_hash, check_password_hash

from .db_session import SqlAlchemyBase


class Doctor(SqlAlchemyBase):
    __tablename__ = "doctors"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    email: Mapped[str] = mapped_column(String(128), unique=True, index=True, nullable=False)
    phone_number: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    specialization: Mapped[str] = mapped_column(String(128), nullable=False)
    password: Mapped[str] = mapped_column(String(128), nullable=False)
    place_id: Mapped[int] = mapped_column(Integer, ForeignKey("places.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    
    # Relationship для удобства доступа к месту
    place: Mapped["Place"] = relationship("Place", back_populates="doctors")

    def set_password(self, password: str) -> None:
        """Установить пароль (хешированный)"""
        self.password = generate_password_hash(password)
    
    def check_password(self, password: str) -> bool:
        """Проверить пароль"""
        return check_password_hash(self.password, password)

