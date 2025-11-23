from flask import Blueprint, request, jsonify, abort, make_response

import logging
from data.donor import Donor
from services.messaging import SMSMessageService
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from typing import Optional

from schemas import (
    DonorCreate,
    DonorResponse,
    NotificationRequest,
    NotificationResponse,
)
from .dependencies import get_db_session, get_message_service

donors_router = Blueprint("donors", __name__, url_prefix="/donors")
logger = logging.getLogger(__name__)


def _get_donor_or_404(session, donor_code: str) -> Donor:
    donor = session.query(Donor).filter(Donor.donor_code == donor_code).one_or_none()
    if donor is None:
        logger.warning(f"Donor with code '{donor_code}' not found.")
        response = make_response(jsonify({"error": f"Donor with code '{donor_code}' not found."}), 404)
        abort(response)
    return donor


@donors_router.post("/")
def create_or_update_donor():
    """Зарегистрировать нового донора"""
    session = get_db_session()
    try:
        payload = DonorCreate.model_validate(request.get_json())
        
        logger.info(f"Creating or updating donor: {payload.donor_code}")
        existing_donor = session.query(Donor).filter(
            Donor.donor_code == payload.donor_code
        ).one_or_none()
        
        if existing_donor:
            response = make_response(jsonify({"error": f"Donor with phone number '{payload.phone_number}' already exists."}), 409)
            abort(response)
        
        donor = Donor(
            donor_code=payload.donor_code,
            phone_number=payload.phone_number,
            gender=payload.gender.value,
            birth_date=payload.birth_date
        )
        session.add(donor)
        session.commit()
        session.refresh(donor)
        logger.info(f"Donor created or updated: {donor.donor_code}")
        return jsonify(DonorResponse.model_validate(donor).model_dump()), 201
    except Exception as e:
        session.rollback()
        logger.error(f"Error creating or updating donor: {str(e)}")
        response = make_response(jsonify({"error": str(e)}), 500)
        abort(response)
    finally:
        session.close()


@donors_router.get("/<donor_code>")
def get_donor(donor_code: str):
    """Получить данные донора по коду"""
    session = get_db_session()
    try:
        donor = _get_donor_or_404(session, donor_code)
        logger.info(f"Donor found: {donor.donor_code}")
        return jsonify(DonorResponse.model_validate(donor).model_dump())
    except Exception as e:
        logger.error(f"Error getting donor: {str(e)}")
        response = make_response(jsonify({"error": str(e)}), 404)
        abort(response)
    finally:
        session.close()


@donors_router.get("/")
def list_donors():
    """Получить список всех доноров"""
    session = get_db_session()
    try:
        donors = session.query(Donor).all()
        logger.info(f"Donors found: {len(donors)}")
        return jsonify([DonorResponse.model_validate(donor).model_dump() for donor in donors])
    except Exception as e:
        logger.error(f"Error getting donors: {str(e)}")
        response = make_response(jsonify({"error": str(e)}), 500)
        abort(response)
    finally:
        session.close()


@donors_router.delete("/<donor_code>")
def delete_donor(donor_code: str):
    """Удалить донора"""
    session = get_db_session()
    try:
        donor = _get_donor_or_404(session, donor_code)
        logger.info(f"Deleting donor: {donor.donor_code}")
        session.delete(donor)
        session.commit()
        logger.info(f"Donor deleted: {donor.donor_code}")
        return "", 204
    except Exception as e:
        session.rollback()
        logger.error(f"Error deleting donor: {str(e)}")
        response = make_response(jsonify({"error": str(e)}), 500)
        abort(response)
    finally:
        session.close()



@donors_router.post("/<donor_code>/notify")
def notify_donor(donor_code: str):
    """Отправить SMS донору"""
    session = get_db_session()
    sms_service: SMSMessageService = get_message_service()
    
    try:
        notification_request = NotificationRequest.model_validate(request.get_json())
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

