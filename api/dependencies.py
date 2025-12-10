from typing import Generator, Optional, Union
from fastapi import Request, Response
from sqlalchemy.orm import Session
import secrets
import time

from data import db_session
from data.donor import Donor
from data.doctor import Doctor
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


SESSION_TTL_SECONDS = 7 * 24 * 60 * 60  # 7 дней


def _regen_session(request: Request) -> None:
    """
    Регенерировать session_id, сохранив данные.
    Starlette не даёт прямой функции, поэтому копируем данные.
    """
    current = dict(request.session)
    request.session.clear()
    request.session.update(current)


def set_session_user(request: Request, user_id: int, user_type: str) -> None:
    """Сохранить пользователя в серверной сессии с отметкой времени."""
    if user_type not in ["donor", "doctor"]:
        raise ValueError("Invalid user_type")
    _regen_session(request)
    request.session["user"] = {
        "user_id": user_id,
        "user_type": user_type,
        "ts": int(time.time()),
    }


def clear_session(request: Request) -> None:
    """Очистить сессию пользователя."""
    request.session.pop("user", None)
    _regen_session(request)


def get_current_user_from_session(request: Request, session: Session) -> Optional[Union[Donor, Doctor]]:
    """
    Получить текущего пользователя из серверной сессии.
    Возвращает None, если сессия отсутствует, просрочена или пользователь не найден.
    """
    user_data = request.session.get("user")
    if not user_data:
        return None

    ts = user_data.get("ts")
    if ts is None or (time.time() - ts) > SESSION_TTL_SECONDS:
        clear_session(request)
        return None

    user_id = user_data.get("user_id")
    user_type = user_data.get("user_type")
    if user_id is None or user_type not in ["donor", "doctor"]:
        clear_session(request)
        return None

    if user_type == "donor":
        user = session.query(Donor).filter(Donor.id == user_id).one_or_none()
    else:
        user = session.query(Doctor).filter(Doctor.id == user_id).one_or_none()

    if not user:
        clear_session(request)
        return None

    return user


def get_or_create_csrf_token(request: Request) -> str:
    """Получить или создать CSRF-токен и сохранить его в сессии."""
    token = request.session.get("csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        request.session["csrf_token"] = token
    return token


def validate_csrf(request: Request, provided_token: Optional[str]) -> None:
    """Проверить совпадение CSRF-токена, иначе выбросить 403."""
    from fastapi import HTTPException, status

    session_token = request.session.get("csrf_token")
    if not session_token or not provided_token or session_token != provided_token:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "CSRF token mismatch")
