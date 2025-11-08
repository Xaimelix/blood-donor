from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from .db_session import SqlAlchemyBase


class Donor(SqlAlchemyBase):
    __tablename__ = "donors"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    donor_code: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    phone_number: Mapped[str] = mapped_column(String(32), nullable=False)


