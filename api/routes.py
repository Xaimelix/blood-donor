import logging
from datetime import datetime
from typing import Optional

from flask import Blueprint, request, jsonify, abort, make_response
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

router = Blueprint("donors", __name__, url_prefix="/donors")
logger = logging.getLogger(__name__)


def _get_donor_or_404(session: Session, donor_code: str) -> Donor:
    donor = session.query(Donor).filter(Donor.donor_code == donor_code).one_or_none()
    if donor is None:
        response = make_response(jsonify({"error": f"Donor with code '{donor_code}' not found."}), 404)
        abort(response)
    return donor


@router.post("/")
def create_or_update_donor():
    """Создать или обновить донора"""
    session = get_db_session()
    
    try:
        payload = DonorCreate.model_validate(request.get_json())
        logger.info(f"Создание/обновление донора: код={payload.donor_code}, телефон={payload.phone_number}")
        
        donor = session.query(Donor).filter(Donor.donor_code == payload.donor_code).one_or_none()
        if donor:
            logger.info(f"Обновление существующего донора: {payload.donor_code}")
            donor.phone_number = payload.phone_number
        else:
            logger.info(f"Создание нового донора: {payload.donor_code}")
            donor = Donor(donor_code=payload.donor_code, phone_number=payload.phone_number)
            session.add(donor)
        session.commit()
        session.refresh(donor)
        logger.info(f"Донор успешно сохранен: {payload.donor_code}")
        return jsonify(DonorResponse.model_validate(donor).model_dump()), 201
    except Exception as e:
        session.rollback()
        donor_code = payload.donor_code if 'payload' in locals() else 'unknown'
        logger.error(f"Ошибка при создании/обновлении донора {donor_code}: {str(e)}", exc_info=True)
        response = make_response(jsonify({"error": str(e)}), 500)
        abort(response)
    finally:
        session.close()


@router.get("/<donor_code>")
def get_donor(donor_code: str):
    """Получить данные донора по коду"""
    session = get_db_session()
    try:
        logger.info(f"Запрос данных донора: {donor_code}")
        donor = _get_donor_or_404(session, donor_code)
        logger.info(f"Данные донора получены: {donor_code}")
        return jsonify(DonorResponse.model_validate(donor).model_dump())
    except Exception as e:
        logger.warning(f"Донор не найден: {donor_code}")
        response = make_response(jsonify({"error": str(e)}), 404)
        abort(response)
    finally:
        session.close()


@router.post("/<donor_code>/notify")
def notify_donor(donor_code: str):
    """Отправить SMS донору"""
    session = get_db_session()
    sms_service = get_message_service()
    
    try:
        notification_request = NotificationRequest.model_validate(request.get_json())
        logger.info(f"Запрос на отправку SMS донору: {donor_code}")
        
        donor = _get_donor_or_404(session, donor_code)
        message = notification_request.message or (
            f"Спасибо, донор {donor.donor_code}! "
            "Ваш вклад спас жизнь пациенту."
        )
        planned_at: Optional[int] = None
        if notification_request.scheduled_at:
            if notification_request.scheduled_at < datetime.utcnow():
                logger.warning(f"Попытка отправить SMS в прошлом для донора {donor_code}")
                response = make_response(jsonify({"error": "scheduled_at не может быть в прошлом."}), 400)
                abort(response)
            planned_at = int(notification_request.scheduled_at.timestamp())
            logger.info(f"SMS запланирована на {notification_request.scheduled_at} для донора {donor_code}")

        logger.info(f"Отправка SMS донору {donor_code} на номер {donor.phone_number}")
        transport_response = sms_service.send_message(
            donor.phone_number,
            message,
            planned_at,
        )
        logger.info(f"SMS успешно отправлена донору {donor_code}, ответ: {transport_response}")
        return jsonify(NotificationResponse(
            donor_code=donor.donor_code,
            phone_number=donor.phone_number,
            transport_response=transport_response,
        ).model_dump())
    except Exception as e:
        logger.error(f"Ошибка при отправке SMS донору {donor_code}: {str(e)}", exc_info=True)
        response = make_response(jsonify({"error": str(e)}), 500)
        abort(response)
    finally:
        session.close()


