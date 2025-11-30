from typing import Generator, Optional, Union
from fastapi import Request, Response
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
import json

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


def set_auth_cookie(response: Union[Response, RedirectResponse], user_id: int, user_type: str) -> None:
    """
    Установить cookie с информацией о пользователе
    
    Args:
        response: Response объект для установки cookie
        user_id: ID пользователя
        user_type: Тип пользователя ('donor' или 'doctor')
    """
    cookie_data = {
        "user_id": user_id,
        "user_type": user_type
    }
    cookie_value = json.dumps(cookie_data)
    
    # Устанавливаем cookie на 30 дней
    max_age = 30 * 24 * 60 * 60  # 30 дней в секундах
    
    response.set_cookie(
        key="user_auth",
        value=cookie_value,
        max_age=max_age,
        httponly=True,
        secure=True,
        samesite="lax"
    )


def get_current_user_from_cookie(request: Request, session: Session) -> Optional[Union[Donor, Doctor]]:
    """
    Получить текущего пользователя из cookie
    
    Args:
        request: Request объект для чтения cookies
        session: Сессия базы данных
        
    Returns:
        Donor или Doctor объект, или None если пользователь не аутентифицирован
    """
    try:
        cookie_value = request.cookies.get("user_auth")
        if not cookie_value:
            return None
        
        cookie_data = json.loads(cookie_value)
        user_id = cookie_data.get("user_id")
        user_type = cookie_data.get("user_type")
        
        if user_id is None or not user_type:
            return None
        
        # Валидация типа пользователя
        if user_type not in ["donor", "doctor"]:
            return None
        
        # Получаем пользователя из БД
        if user_type == "donor":
            user = session.query(Donor).filter(Donor.id == user_id).one_or_none()
        else:  # doctor
            user = session.query(Doctor).filter(Doctor.id == user_id).one_or_none()
        
        return user
    except (json.JSONDecodeError, KeyError, ValueError, TypeError):
        # Если cookie поврежден или имеет неверный формат, возвращаем None
        return None
