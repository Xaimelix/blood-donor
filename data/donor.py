# data/donor.py UNIFIED WITH USER MODEL
from datetime import date
from sqlalchemy import String, Date
from sqlalchemy.orm import Mapped, mapped_column

from .db_session import SqlAlchemyBase
from werkzeug.security import generate_password_hash, check_password_hash

class Donor(SqlAlchemyBase):
    __tablename__ = "donors"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    phone_number: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    gender: Mapped[str] = mapped_column(String(16), nullable=False)
    birth_date: Mapped[date] = mapped_column(Date, nullable=False)
    password: Mapped[str] = mapped_column(String(128), nullable=False)

    def set_password(self, password: str) -> None:
        self.password = generate_password_hash(password)
    
    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password, password)
    
    @property
    def role(self) -> str:
        """Возвращает роль пользователя"""
        return "donor"

