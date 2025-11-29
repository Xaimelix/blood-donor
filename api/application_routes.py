from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from typing import List
import logging

from data.application import Application
from data.donor import Donor
from data.doctor import Doctor
from schemas import ApplicationCreate, ApplicationResponse, ApplicationUpdate
from .dependencies import get_db_session

router = APIRouter()
logger = logging.getLogger(__name__)


def _get_application_or_404(session: Session, application_id: int) -> Application:
    """Получить заявку по ID или выбросить 404"""
    application = session.query(Application).filter(Application.id == application_id).one_or_none()
    if application is None:
        logger.warning(f"Application with id '{application_id}' not found.")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application with id '{application_id}' not found."
        )
    return application


def _verify_donor_exists(session: Session, donor_id: int) -> None:
    """Проверить, что донор существует"""
    donor = session.query(Donor).filter(Donor.id == donor_id).one_or_none()
    if donor is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Donor with id '{donor_id}' not found."
        )


def _verify_doctor_exists(session: Session, doctor_id: int) -> None:
    """Проверить, что врач существует"""
    doctor = session.query(Doctor).filter(Doctor.id == doctor_id).one_or_none()
    if doctor is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Doctor with id '{doctor_id}' not found."
        )


@router.post("/", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED)
def create_application(
    payload: ApplicationCreate,
    session: Session = Depends(get_db_session)
):
    """Создать новую заявку на донорство"""
    try:
        logger.info(f"Creating application for donor_id={payload.donor_id}, doctor_id={payload.doctor_id}")
        
        # Проверяем существование донора и врача
        _verify_donor_exists(session, payload.donor_id)
        _verify_doctor_exists(session, payload.doctor_id)
        
        application = Application(
            donor_id=payload.donor_id,
            doctor_id=payload.doctor_id,
            status=payload.status,
            place=payload.place,
            date=payload.date,
            time=payload.time
        )
        
        session.add(application)
        session.commit()
        session.refresh(application)
        logger.info(f"Application created: id={application.id}")
        return ApplicationResponse.model_validate(application)
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Error creating application: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/", response_model=List[ApplicationResponse])
def list_applications(session: Session = Depends(get_db_session)):
    """Получить список всех заявок"""
    try:
        applications = session.query(Application).all()
        logger.info(f"Applications found: {len(applications)}")
        return [ApplicationResponse.model_validate(app) for app in applications]
    except Exception as e:
        logger.error(f"Error getting applications: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/{application_id}", response_model=ApplicationResponse)
def get_application(
    application_id: int,
    session: Session = Depends(get_db_session)
):
    """Получить заявку по ID"""
    try:
        application = _get_application_or_404(session, application_id)
        logger.info(f"Application found: id={application.id}")
        return ApplicationResponse.model_validate(application)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting application: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.put("/{application_id}", response_model=ApplicationResponse)
def update_application(
    application_id: int,
    payload: ApplicationUpdate,
    session: Session = Depends(get_db_session)
):
    """Обновить заявку"""
    try:
        application = _get_application_or_404(session, application_id)
        
        # Проверяем, что хотя бы одно поле обновляется
        has_updates = any([
            payload.donor_id is not None,
            payload.doctor_id is not None,
            payload.status is not None,
            payload.place is not None,
            payload.date is not None,
            payload.time is not None
        ])
        
        if not has_updates:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No fields provided for update."
            )
        
        # Обновляем поля, если они предоставлены
        if payload.donor_id is not None:
            _verify_donor_exists(session, payload.donor_id)
            application.donor_id = payload.donor_id
        
        if payload.doctor_id is not None:
            _verify_doctor_exists(session, payload.doctor_id)
            application.doctor_id = payload.doctor_id
        
        if payload.status is not None:
            application.status = payload.status
        
        if payload.place is not None:
            application.place = payload.place
        
        if payload.date is not None:
            application.date = payload.date
        
        if payload.time is not None:
            application.time = payload.time
        
        session.commit()
        session.refresh(application)
        logger.info(f"Application updated: id={application.id}")
        return ApplicationResponse.model_validate(application)
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Error updating application: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(
    application_id: int,
    session: Session = Depends(get_db_session)
):
    """Удалить заявку"""
    try:
        application = _get_application_or_404(session, application_id)
        logger.info(f"Deleting application: id={application.id}")
        session.delete(application)
        session.commit()
        logger.info(f"Application deleted: id={application.id}")
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Error deleting application: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/donor/{donor_id}", response_model=List[ApplicationResponse])
def get_applications_by_donor(
    donor_id: int,
    session: Session = Depends(get_db_session)
):
    """Получить все заявки конкретного донора"""
    try:
        _verify_donor_exists(session, donor_id)
        applications = session.query(Application).filter(Application.donor_id == donor_id).all()
        logger.info(f"Applications found for donor_id={donor_id}: {len(applications)}")
        return [ApplicationResponse.model_validate(app) for app in applications]
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting applications by donor: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/doctor/{doctor_id}", response_model=List[ApplicationResponse])
def get_applications_by_doctor(
    doctor_id: int,
    session: Session = Depends(get_db_session)
):
    """Получить все заявки конкретного врача"""
    try:
        _verify_doctor_exists(session, doctor_id)
        applications = session.query(Application).filter(Application.doctor_id == doctor_id).all()
        logger.info(f"Applications found for doctor_id={doctor_id}: {len(applications)}")
        return [ApplicationResponse.model_validate(app) for app in applications]
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting applications by doctor: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


