from collections.abc import Iterator

from fastapi import Depends
from sqlalchemy.orm import Session

from data import db_session
from services.messaging import SMSMessageService


def get_db_session() -> Iterator[Session]:
    session = db_session.create_session()
    try:
        yield session
    finally:
        session.close()


def get_message_service() -> SMSMessageService:
    return SMSMessageService()


