from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field, EmailStr

from data.user import Gender


class DonorCreate(BaseModel):
    phone_number: str = Field(..., min_length=5, max_length=32)
    gender: Gender = Field(..., description="Пол: male, female, other")
    birth_date: date = Field(..., description="Дата рождения (YYYY-MM-DD)")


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

# UserCreate and UserResponse are not used in the project, saved for legacy support
class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=128, description="Имя пользователя")
    gender: Gender = Field(..., description="Пол: male, female, other")
    birth_date: date = Field(..., description="Дата рождения (YYYY-MM-DD)")
    phone_number: str = Field(..., min_length=5, max_length=32, description="Номер телефона")


class UserResponse(BaseModel):
    id: int
    name: str
    gender: str
    birth_date: date
    phone_number: str

    class Config:
        from_attributes = True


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
    password: str = Field(..., min_length=6, description="Пароль для аутентификации (минимум 6 символов)")


class DoctorResponse(BaseModel):
    id: int
    name: str
    email: str
    phone_number: str
    specialization: str
    created_at: datetime

    class Config:
        from_attributes = True


class DoctorUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=128, description="Имя врача")
    phone_number: Optional[str] = Field(None, min_length=5, max_length=32, description="Номер телефона")
    specialization: Optional[str] = Field(None, min_length=1, max_length=128, description="Специализация врача")
    email: Optional[EmailStr] = Field(None, description="Email адрес врача (уникальный)")
    password: Optional[str] = Field(None, min_length=6, description="Новый пароль (минимум 6 символов)")


class ApplicationCreate(BaseModel):
    status: str = Field(..., min_length=1, max_length=128, description="Статус заявки")
    place_id: int = Field(..., description="ID места проведения донации")
    date: datetime = Field(..., description="Дата донации")
    time: datetime = Field(..., description="Время донации")


class ApplicationResponse(BaseModel):
    id: int
    status: str
    place_id: int
    date: datetime
    time: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class ApplicationUpdate(BaseModel):
    status: Optional[str] = Field(None, min_length=1, max_length=128, description="Статус заявки")
    place_id: Optional[int] = Field(None, description="ID места проведения донации")
    date: Optional[datetime] = Field(None, description="Дата донации")
    time: Optional[datetime] = Field(None, description="Время донации")


class TelegramBridgeCreate(BaseModel):
    telegram_id: int = Field(..., description="Telegram ID пользователя")
    donor_id: Optional[int] = Field(None, description="ID донора (опционально)")


class TelegramBridgeResponse(BaseModel):
    telegram_id: int
    donor_id: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True


class TelegramBridgeUpdate(BaseModel):
    donor_id: Optional[int] = Field(None, description="ID донора (опционально)")


class PlaceCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=128, description="Название места донации")
    address: str = Field(..., min_length=1, max_length=128, description="Адрес места донации")
    city: str = Field(..., min_length=1, max_length=128, description="Город")


class PlaceResponse(BaseModel):
    id: int
    name: str
    address: str
    city: str

    class Config:
        from_attributes = True


class PlaceUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=128, description="Название места донации")
    address: Optional[str] = Field(None, min_length=1, max_length=128, description="Адрес места донации")
    city: Optional[str] = Field(None, min_length=1, max_length=128, description="Город")


class PlacesToDoctorsCreate(BaseModel):
    place_id: int = Field(..., description="ID места донации")
    doctor_id: int = Field(..., description="ID врача")


class PlacesToDoctorsResponse(BaseModel):
    place_id: int
    doctor_id: int
    created_at: datetime

    class Config:
        from_attributes = True


