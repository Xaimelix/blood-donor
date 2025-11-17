from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from data.donor import Donor
from schemas import (
    DonorCreate,
    DonorResponse,
    NotificationRequest,
    NotificationResponse,
)
from services.messaging import SMSMessageService

from .dependencies import get_db_session, get_message_service

router = APIRouter(prefix="/donors", tags=["donors"])


def _get_donor_or_404(session: Session, donor_code: str) -> Donor:
    donor = session.query(Donor).filter(Donor.donor_code == donor_code).one_or_none()
    if donor is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Donor with code '{donor_code}' not found."
        )
    return donor


@router.post(
    "/",
    response_model=DonorResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать или обновить донора"
)
def create_or_update_donor(
    payload: DonorCreate,
    session: Session = Depends(get_db_session)
) -> DonorResponse:
    donor = session.query(Donor).filter(Donor.donor_code == payload.donor_code).one_or_none()
    if donor:
        donor.phone_number = payload.phone_number
    else:
        donor = Donor(donor_code=payload.donor_code, phone_number=payload.phone_number)
        session.add(donor)
    session.commit()
    session.refresh(donor)
    return DonorResponse.model_validate(donor)


@router.get(
    "/{donor_code}",
    response_model=DonorResponse,
    summary="Получить данные донора по коду"
)
def get_donor(
    donor_code: str,
    session: Session = Depends(get_db_session)
) -> DonorResponse:
    donor = _get_donor_or_404(session, donor_code)
    return DonorResponse.model_validate(donor)


@router.post(
    "/{donor_code}/notify",
    response_model=NotificationResponse,
    summary="Отправить SMS донору"
)
def notify_donor(
    donor_code: str,
    request: NotificationRequest,
    session: Session = Depends(get_db_session),
    sms_service: SMSMessageService = Depends(get_message_service),
) -> NotificationResponse:
    donor = _get_donor_or_404(session, donor_code)
    message = request.message or (
        f"Спасибо, донор {donor.donor_code}! "
        "Ваш вклад спас жизнь пациенту."
    )
    planned_at: Optional[int] = None
    if request.scheduled_at:
        if request.scheduled_at < datetime.utcnow():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="scheduled_at не может быть в прошлом."
            )
        planned_at = int(request.scheduled_at.timestamp())

    transport_response = sms_service.send_message(
        donor.phone_number,
        message,
        planned_at,
    )
    return NotificationResponse(
        donor_code=donor.donor_code,
        phone_number=donor.phone_number,
        transport_response=transport_response,
    )


