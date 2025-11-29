from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from typing import Optional
import logging

from data.donor import Donor
from services.messaging import SMSMessageService
from schemas import (
    DonorResponse,
    NotificationRequest,
    NotificationResponse,
)
from .dependencies import get_db_session, get_message_service

router = APIRouter()
logger = logging.getLogger(__name__)


def _get_donor_by_id_or_404(session: Session, donor_id: int) -> Donor:
    """Получить донора по ID или выбросить 404"""
    donor = session.query(Donor).filter(Donor.id == donor_id).one_or_none()
    if donor is None:
        logger.warning(f"Donor with id '{donor_id}' not found.")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Donor with id '{donor_id}' not found."
        )
    return donor


@router.get("/", response_model=list[DonorResponse])
def list_donors(session: Session = Depends(get_db_session)):
    """Получить список всех доноров"""
    try:
        donors = session.query(Donor).all()
        logger.info(f"Donors found: {len(donors)}")
        result = []
        for donor in donors:
            try:
                result.append(DonorResponse.model_validate(donor))
            except Exception as validation_error:
                logger.warning(
                    f"Validation error for donor id={donor.id}: {str(validation_error)}"
                )
                # Пропускаем донора с ошибкой валидации, но продолжаем обработку остальных
                continue
        logger.info(f"Successfully serialized {len(result)} donors")
        return result
    except Exception as e:
        logger.error(f"Error getting donors: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/{donor_id}", response_model=DonorResponse)
def get_donor(
    donor_id: int,
    session: Session = Depends(get_db_session)
):
    """Получить данные донора по ID"""
    try:
        donor = _get_donor_by_id_or_404(session, donor_id)
        logger.info(f"Donor found: id={donor.id}")
        return DonorResponse.model_validate(donor)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting donor: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.delete("/{donor_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_donor(
    donor_id: int,
    session: Session = Depends(get_db_session)
):
    """Удалить донора по ID"""
    try:
        donor = _get_donor_by_id_or_404(session, donor_id)
        logger.info(f"Deleting donor: id={donor.id}")
        session.delete(donor)
        session.commit()
        logger.info(f"Donor deleted: id={donor.id}")
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Error deleting donor: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/{donor_id}/notify", response_model=NotificationResponse)
def notify_donor(
    donor_id: int,
    notification_request: NotificationRequest,
    session: Session = Depends(get_db_session),
    sms_service: SMSMessageService = Depends(get_message_service)
):
    """Отправить SMS донору"""
    try:
        logger.info(f"Notification request: {notification_request}")
        
        donor: Donor = _get_donor_by_id_or_404(session, donor_id)
        message = notification_request.message or (
            "Спасибо за ваше донорство! "
            "Ваш вклад спас жизнь пациенту."
        )
        logger.info(f"Message: {message}")
        
        planned_at: Optional[int] = None
        if notification_request.scheduled_at:
            if notification_request.scheduled_at < datetime.now(timezone.utc):
                logger.warning(f"Попытка отправить SMS в прошлом для донора id={donor_id}")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="scheduled_at не может быть в прошлом."
                )
            planned_at = int(notification_request.scheduled_at.timestamp())
            logger.info(f"SMS запланирована на {notification_request.scheduled_at} для донора id={donor_id}")

        logger.info(f"Отправка SMS донору id={donor_id} на номер {donor.phone_number}")
        transport_response = sms_service.send_message(
            donor.phone_number,
            message,
            planned_at,
        )
        logger.info(f"SMS успешно отправлена донору id={donor_id}, ответ: {transport_response}")
        
        return NotificationResponse(
            donor_id=donor.id,
            phone_number=donor.phone_number,
            transport_response=transport_response,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка при отправке SMS донору id={donor_id}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
