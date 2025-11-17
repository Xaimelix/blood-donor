from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class DonorBase(BaseModel):
    donor_code: str = Field(..., min_length=3, max_length=64)


class DonorCreate(DonorBase):
    phone_number: str = Field(..., min_length=5, max_length=32)


class DonorResponse(DonorBase):
    phone_number: str

    class Config:
        orm_mode = True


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


