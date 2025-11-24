from typing import Generator
from fastapi import Depends
from sqlalchemy.orm import Session

from data import db_session
from services.messaging import SMSMessageService


def get_db_session() -> Generator[Session, None, None]:
    """Dependency для получения сессии базы данных"""
    session = db_session.create_session()
    try:
        yield session
    finally:
        session.close()


def get_message_service() -> SMSMessageService:
    """Dependency для получения сервиса отправки SMS"""
    return SMSMessageService()
