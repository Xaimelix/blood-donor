from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field

from data.user import Gender


class DonorBase(BaseModel):
    donor_code: str = Field(..., min_length=3, max_length=64)


class DonorCreate(DonorBase):
    phone_number: str = Field(..., min_length=5, max_length=32)
    gender: Gender = Field(..., description="Пол: male, female, other")
    birth_date: date = Field(..., description="Дата рождения (YYYY-MM-DD)")


class DonorResponse(DonorBase):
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
    donor_code: str
    phone_number: str
    transport_response: dict

# UserCreate and UserResponse are not used in the project, saved for legacy support
class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=128, description="Имя пользователя")
    gender: Gender = Field(..., description="Пол: male, female, other")
    birth_date: date = Field(..., description="Дата рождения (YYYY-MM-DD)")
    phone_number: str = Field(..., min_length=5, max_length=32, description="Номер телефона")
    is_doc: bool = Field(
        default=False,
        description="Флаг врача: True — врач, False — обычный пользователь"
    )


class UserResponse(BaseModel):
    id: int
    name: str
    gender: str
    birth_date: date
    phone_number: str
    is_doc: bool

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


