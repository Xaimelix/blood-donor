from sqlalchemy.orm import Session

from data import db_session
from services.messaging import SMSMessageService


def get_db_session() -> Session:
    """Получить сессию базы данных"""
    return db_session.create_session()


def get_message_service() -> SMSMessageService:
    """Получить сервис отправки SMS"""
    return SMSMessageService()


