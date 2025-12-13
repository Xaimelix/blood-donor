from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field, EmailStr



class DonorResponse(BaseModel):
    """Схема ответа для донора"""
    id: int
    phone_number: str
    gender: str
    birth_date: date

    class Config:
        from_attributes = True


class NotificationRequest(BaseModel):
    message: Optional[str] = Field(
        None,
        description="Custom text. If omitted, используется дефолтный шаблон."
    )
    scheduled_at: Optional[datetime] = Field(
        None,
        description="Опциональное время отправки (UTC)."
    )


class NotificationResponse(BaseModel):
    donor_id: int
    phone_number: str
    transport_response: dict


class SupportRequestCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=128, description="Имя отправителя")
    email: str = Field(..., description="Email адрес")
    subject: str = Field(..., min_length=1, max_length=256, description="Тема обращения")
    message: str = Field(..., min_length=1, description="Текст сообщения")


class SupportRequestResponse(BaseModel):
    id: int
    name: str
    email: str
    subject: str
    message: str
    created_at: datetime

    class Config:
        from_attributes = True


class DoctorCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=128, description="Имя врача")
    email: EmailStr = Field(..., description="Email адрес врача (уникальный)")
    phone_number: str = Field(..., min_length=5, max_length=32, description="Номер телефона")
    specialization: str = Field(..., min_length=1, max_length=128, description="Специализация врача")
    place_id: int = Field(..., description="ID места донации (больницы), к которому привязан врач")
    password: str = Field(..., min_length=6, description="Пароль для аутентификации (минимум 6 символов)")


class DoctorResponse(BaseModel):
    id: int
    name: str
    email: str
    phone_number: str
    specialization: str
    place_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class DoctorUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=128, description="Имя врача")
    phone_number: Optional[str] = Field(None, min_length=5, max_length=32, description="Номер телефона")
    specialization: Optional[str] = Field(None, min_length=1, max_length=128, description="Специализация врача")
    email: Optional[EmailStr] = Field(None, description="Email адрес врача (уникальный)")
    place_id: Optional[int] = Field(None, description="ID места донации (больницы), к которому привязан врач")
    password: Optional[str] = Field(None, min_length=6, description="Новый пароль (минимум 6 символов)")


class ApplicationCreate(BaseModel):
    place_id: int = Field(..., description="ID места проведения донации")
    status: str = Field(..., min_length=1, max_length=128, description="Статус заявки")
    date: datetime = Field(..., description="Дата донации")
    time: datetime = Field(..., description="Время донации")
    type: str = Field(..., min_length=1, max_length=128, description="Тип донации: плазма, кровь, плазма+кровь")


class ApplicationResponse(BaseModel):
    id: int
    place_id: int
    status: str
    date: datetime
    time: datetime
    type: str
    created_at: datetime

    class Config:
        from_attributes = True


class ApplicationUpdate(BaseModel):
    place_id: Optional[int] = Field(None, description="ID места проведения донации")
    status: Optional[str] = Field(None, min_length=1, max_length=128, description="Статус заявки")
    date: Optional[datetime] = Field(None, description="Дата донации")
    time: Optional[datetime] = Field(None, description="Время донации")
    type: Optional[str] = Field(None, min_length=1, max_length=128, description="Тип донации: плазма, кровь, плазма+кровь")


class ApplicationToDonorCreate(BaseModel):
    application_id: int = Field(..., description="ID заявки (слота)")
    donor_id: int = Field(..., description="ID донора")
    status: str = Field(..., min_length=1, max_length=128, description="Статус записи")


class ApplicationToDonorResponse(BaseModel):
    id: int
    application_id: int
    donor_id: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class ApplicationToDonorUpdate(BaseModel):
    status: Optional[str] = Field(None, min_length=1, max_length=128, description="Статус записи")


class PlaceCreate(BaseModel):
    """Схема создания места донации"""
    name: str = Field(..., min_length=1, max_length=128, description="Название места донации")
    address: str = Field(..., min_length=1, max_length=128, description="Адрес места донации")
    city: str = Field(..., min_length=1, max_length=128, description="Город")


class PlaceResponse(BaseModel):
    """Схема ответа для места донации"""
    id: int
    name: str
    address: str
    city: str

    class Config:
        from_attributes = True


class PlaceUpdate(BaseModel):
    """Схема обновления места донации"""
    name: Optional[str] = Field(None, min_length=1, max_length=128, description="Название места донации")
    address: Optional[str] = Field(None, min_length=1, max_length=128, description="Адрес места донации")
    city: Optional[str] = Field(None, min_length=1, max_length=128, description="Город")


class TelegramBridgeCreate(BaseModel):
    """Схема создания связки Telegram"""
    telegram_id: int = Field(..., description="ID пользователя в Telegram")
    donor_id: Optional[int] = Field(None, description="ID донора (опционально)")


class TelegramBridgeResponse(BaseModel):
    """Схема ответа для связки Telegram"""
    telegram_id: int
    donor_id: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True


class TelegramBridgeUpdate(BaseModel):
    """Схема обновления связки Telegram"""
    donor_id: Optional[int] = Field(None, description="ID донора (может быть None для отвязки)")

