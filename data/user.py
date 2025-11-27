# data/user.py DO NOT USE THIS FILE, SAVED FOR LEGACY SUPPORT
from datetime import date
from enum import Enum as PyEnum

from sqlalchemy import String, Date, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from .db_session import SqlAlchemyBase


class Gender(PyEnum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class User(SqlAlchemyBase):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    gender: Mapped[str] = mapped_column(String(16), nullable=False)
    birth_date: Mapped[date] = mapped_column(Date, nullable=False)
    phone_number: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)
    is_doc: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="0")

