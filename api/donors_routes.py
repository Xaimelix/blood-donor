from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional
import logging

from data.donor import Donor
from services.messaging import SMSMessageService
from schemas import (
    DonorCreate,
    DonorResponse,
    NotificationRequest,
    NotificationResponse,
)
from .dependencies import get_db_session, get_message_service

router = APIRouter()
logger = logging.getLogger(__name__)


def _get_donor_or_404(session: Session, donor_code: str) -> Donor:
    """Получить донора или выбросить 404"""
    donor = session.query(Donor).filter(Donor.donor_code == donor_code).one_or_none()
    if donor is None:
        logger.warning(f"Donor with code '{donor_code}' not found.")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Donor with code '{donor_code}' not found."
        )
    return donor


@router.post("/", response_model=DonorResponse, status_code=status.HTTP_201_CREATED)
def create_or_update_donor(
    payload: DonorCreate,
    session: Session = Depends(get_db_session)
):
    """Зарегистрировать нового донора"""
    try:
        logger.info(f"Creating or updating donor: {payload.donor_code}")
        existing_donor = session.query(Donor).filter(
            Donor.donor_code == payload.donor_code
        ).one_or_none()
        
        if existing_donor:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Donor with code '{payload.donor_code}' already exists."
            )
        
        donor = Donor(
            donor_code=payload.donor_code,
            phone_number=payload.phone_number,
            gender=payload.gender.value,
            birth_date=payload.birth_date
        )
        session.add(donor)
        session.commit()
        session.refresh(donor)
        logger.info(f"Donor created: {donor.donor_code}")
        return DonorResponse.model_validate(donor)
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Error creating donor: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/{donor_code}", response_model=DonorResponse)
def get_donor(
    donor_code: str,
    session: Session = Depends(get_db_session)
):
    """Получить данные донора по коду"""
    try:
        donor = _get_donor_or_404(session, donor_code)
        logger.info(f"Donor found: {donor.donor_code}")
        return DonorResponse.model_validate(donor)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting donor: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/", response_model=list[DonorResponse])
def list_donors(session: Session = Depends(get_db_session)):
    """Получить список всех доноров"""
    try:
        donors = session.query(Donor).all()
        logger.info(f"Donors found: {len(donors)}")
        return [DonorResponse.model_validate(donor) for donor in donors]
    except Exception as e:
        logger.error(f"Error getting donors: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.delete("/{donor_code}", status_code=status.HTTP_204_NO_CONTENT)
def delete_donor(
    donor_code: str,
    session: Session = Depends(get_db_session)
):
    """Удалить донора"""
    try:
        donor = _get_donor_or_404(session, donor_code)
        logger.info(f"Deleting donor: {donor.donor_code}")
        session.delete(donor)
        session.commit()
        logger.info(f"Donor deleted: {donor.donor_code}")
        return None
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Error deleting donor: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/{donor_code}/notify", response_model=NotificationResponse)
def notify_donor(
    donor_code: str,
    notification_request: NotificationRequest,
    session: Session = Depends(get_db_session),
    sms_service: SMSMessageService = Depends(get_message_service)
):
    """Отправить SMS донору"""
    try:
        logger.info(f"Notification request: {notification_request}")
        
        donor: Donor = _get_donor_or_404(session, donor_code)
        message = notification_request.message or (
            f"Спасибо, донор {donor.donor_code}! "
            "Ваш вклад спас жизнь пациенту."
        )
        logger.info(f"Message: {message}")
        
        planned_at: Optional[int] = None
        if notification_request.scheduled_at:
            if notification_request.scheduled_at < datetime.utcnow():
                logger.warning(f"Попытка отправить SMS в прошлом для донора {donor_code}")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="scheduled_at не может быть в прошлом."
                )
            planned_at = int(notification_request.scheduled_at.timestamp())
            logger.info(f"SMS запланирована на {notification_request.scheduled_at} для донора {donor_code}")

        logger.info(f"Отправка SMS донору {donor_code} на номер {donor.phone_number}")
        transport_response = sms_service.send_message(
            donor.phone_number,
            message,
            planned_at,
        )
        logger.info(f"SMS успешно отправлена донору {donor_code}, ответ: {transport_response}")
        
        return NotificationResponse(
            donor_code=donor.donor_code,
            phone_number=donor.phone_number,
            transport_response=transport_response,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка при отправке SMS донору {donor_code}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
