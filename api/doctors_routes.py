from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from typing import List
import logging

from data.doctor import Doctor
from data.places import Place
from schemas import DoctorCreate, DoctorResponse, DoctorUpdate
from .dependencies import get_db_session

router = APIRouter()
logger = logging.getLogger(__name__)


def _get_doctor_or_404(session: Session, doctor_id: int) -> Doctor:
    """Получить врача по ID или выбросить 404"""
    doctor = session.query(Doctor).filter(Doctor.id == doctor_id).one_or_none()
    if doctor is None:
        logger.warning(f"Doctor with id '{doctor_id}' not found.")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Doctor with id '{doctor_id}' not found."
        )
    return doctor


def _verify_place_exists(session: Session, place_id: int) -> None:
    """Проверить, что место существует"""
    place = session.query(Place).filter(Place.id == place_id).one_or_none()
    if place is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Place with id '{place_id}' not found."
        )


@router.post("/", response_model=DoctorResponse, status_code=status.HTTP_201_CREATED)
def create_doctor(
    payload: DoctorCreate,
    session: Session = Depends(get_db_session)
):
    """Зарегистрировать нового врача"""
    try:
        logger.info(f"Creating doctor: {payload.email}")
        
        # Проверяем существование места
        _verify_place_exists(session, payload.place_id)
        
        # Проверяем, не существует ли уже врач с таким email
        existing_doctor_by_email = session.query(Doctor).filter(
            Doctor.email == payload.email
        ).one_or_none()
        
        if existing_doctor_by_email:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Doctor with email '{payload.email}' already exists."
            )
        
        # Проверяем, не существует ли уже врач с таким номером телефона
        existing_doctor_by_phone = session.query(Doctor).filter(
            Doctor.phone_number == payload.phone_number
        ).one_or_none()
        
        if existing_doctor_by_phone:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Doctor with phone number '{payload.phone_number}' already exists."
            )
        
        
        doctor = Doctor(
            name=payload.name,
            email=payload.email,
            phone_number=payload.phone_number,
            specialization=payload.specialization,
            place_id=payload.place_id
        )
        doctor.set_password(payload.password)
        
        session.add(doctor)
        session.commit()
        session.refresh(doctor)
        logger.info(f"Doctor created: {doctor.email}")
        return DoctorResponse.model_validate(doctor)
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Error creating doctor: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/", response_model=List[DoctorResponse])
def list_doctors(session: Session = Depends(get_db_session)):
    """Получить список всех врачей"""
    try:
        doctors = session.query(Doctor).all()
        logger.info(f"Doctors found: {len(doctors)}")
        return [DoctorResponse.model_validate(doctor) for doctor in doctors]
    except Exception as e:
        logger.error(f"Error getting doctors: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/place/{place_id}", response_model=List[DoctorResponse])
def get_doctors_by_place(
    place_id: int,
    session: Session = Depends(get_db_session)
):
    """Получить всех врачей для конкретного места донации"""
    try:
        _verify_place_exists(session, place_id)
        doctors = session.query(Doctor).filter(
            Doctor.place_id == place_id
        ).all()
        logger.info(f"Doctors found for place_id={place_id}: {len(doctors)}")
        return [DoctorResponse.model_validate(doctor) for doctor in doctors]
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting doctors by place: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/{doctor_id}", response_model=DoctorResponse)
def get_doctor(
    doctor_id: int,
    session: Session = Depends(get_db_session)
):
    """Получить данные врача по ID"""
    try:
        doctor = _get_doctor_or_404(session, doctor_id)
        logger.info(f"Doctor found: {doctor.email}")
        return DoctorResponse.model_validate(doctor)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting doctor: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.put("/{doctor_id}", response_model=DoctorResponse)
def update_doctor(
    doctor_id: int,
    payload: DoctorUpdate,
    session: Session = Depends(get_db_session)
):
    """Обновить данные врача"""
    try:
        doctor = _get_doctor_or_404(session, doctor_id)
        
        # Проверяем, что хотя бы одно поле обновляется
        has_updates = any([
            payload.name is not None,
            payload.phone_number is not None,
            payload.specialization is not None,
            payload.email is not None,
            payload.password is not None,
            payload.place_id is not None
        ])
        
        if not has_updates:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No fields provided for update."
            )
        
        # Обновляем поля, если они предоставлены
        if payload.name is not None:
            doctor.name = payload.name
        if payload.phone_number is not None:
            # Проверяем уникальность только если номер изменился
            if payload.phone_number != doctor.phone_number:
                existing_doctor = session.query(Doctor).filter(
                    Doctor.phone_number == payload.phone_number,
                    Doctor.id != doctor_id
                ).one_or_none()
                if existing_doctor:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail=f"Doctor with phone number '{payload.phone_number}' already exists."
                    )
            doctor.phone_number = payload.phone_number
        if payload.email is not None:
            # Проверяем уникальность только если email изменился
            if payload.email != doctor.email:
                existing_doctor = session.query(Doctor).filter(
                    Doctor.email == payload.email,
                    Doctor.id != doctor_id
                ).one_or_none()
                if existing_doctor:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail=f"Doctor with email '{payload.email}' already exists."
                    )
            doctor.email = payload.email
        if payload.specialization is not None:
            doctor.specialization = payload.specialization
        if payload.password is not None:
            doctor.set_password(payload.password)
        if payload.place_id is not None:
            # Проверяем существование места перед обновлением
            _verify_place_exists(session, payload.place_id)
            doctor.place_id = payload.place_id
        
        session.commit()
        session.refresh(doctor)
        logger.info(f"Doctor updated: {doctor.email}")
        return DoctorResponse.model_validate(doctor)
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Error updating doctor: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.delete("/{doctor_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_doctor(
    doctor_id: int,
    session: Session = Depends(get_db_session)
):
    """Удалить врача"""
    try:
        doctor = _get_doctor_or_404(session, doctor_id)
        logger.info(f"Deleting doctor: {doctor.email}")
        session.delete(doctor)
        session.commit()
        logger.info(f"Doctor deleted: {doctor.email}")
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Error deleting doctor: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

