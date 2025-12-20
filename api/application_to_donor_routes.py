from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from typing import List
import logging

from data.application_to_donor import Application_to_donor
from data.application import Application
from data.donor import Donor
from schemas import ApplicationToDonorCreate, ApplicationToDonorResponse, ApplicationToDonorUpdate
from .dependencies import get_db_session

router = APIRouter()
logger = logging.getLogger(__name__)


def _get_application_to_donor_or_404(session: Session, record_id: int) -> Application_to_donor:
    """Получить запись по ID или выбросить 404"""
    record = session.query(Application_to_donor).filter(Application_to_donor.id == record_id).one_or_none()
    if record is None:
        logger.warning(f"Application_to_donor with id '{record_id}' not found.")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application_to_donor with id '{record_id}' not found."
        )
    return record


def _verify_application_exists(session: Session, application_id: int) -> None:
    """Проверить, что заявка существует"""
    application = session.query(Application).filter(Application.id == application_id).one_or_none()
    if application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application with id '{application_id}' not found."
        )


def _verify_donor_exists(session: Session, donor_id: int) -> None:
    """Проверить, что донор существует"""
    donor = session.query(Donor).filter(Donor.id == donor_id).one_or_none()
    if donor is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Donor with id '{donor_id}' not found."
        )


def _check_duplicate(session: Session, application_id: int, donor_id: int) -> None:
    """Проверить, что донор не записан дважды на один слот"""
    existing = session.query(Application_to_donor).filter(
        Application_to_donor.application_id == application_id,
        Application_to_donor.donor_id == donor_id
    ).one_or_none()
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Donor with id '{donor_id}' is already registered for application with id '{application_id}'."
        )


@router.post("/", response_model=ApplicationToDonorResponse, status_code=status.HTTP_201_CREATED)
def create_application_to_donor(
    payload: ApplicationToDonorCreate,
    session: Session = Depends(get_db_session)
):
    """Создать новую запись (донор записывается на слот)"""
    try:
        logger.info(f"Creating Application_to_donor: application_id={payload.application_id}, donor_id={payload.donor_id}")
        
        # Проверяем существование Application и Donor
        _verify_application_exists(session, payload.application_id)
        _verify_donor_exists(session, payload.donor_id)
        
        # Проверяем на дубликаты
        _check_duplicate(session, payload.application_id, payload.donor_id)
        
        record = Application_to_donor(
            application_id=payload.application_id,
            donor_id=payload.donor_id,
            status=payload.status
        )
        
        session.add(record)
        session.commit()
        session.refresh(record)
        logger.info(f"Application_to_donor created: id={record.id}")
        return ApplicationToDonorResponse.model_validate(record)
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Error creating Application_to_donor: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/", response_model=List[ApplicationToDonorResponse])
def list_applications_to_donors(session: Session = Depends(get_db_session)):
    """Получить список всех записей"""
    try:
        records = session.query(Application_to_donor).all()
        logger.info(f"Application_to_donor records found: {len(records)}")
        return [ApplicationToDonorResponse.model_validate(record) for record in records]
    except Exception as e:
        logger.error(f"Error getting Application_to_donor records: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# Важно: более специфичные роуты должны быть определены ПЕРЕД общими параметризованными роутами
@router.get("/donor/{donor_id}", response_model=List[ApplicationToDonorResponse])
def get_applications_by_donor(
    donor_id: int,
    session: Session = Depends(get_db_session)
):
    """Получить все записи конкретного донора"""
    try:
        _verify_donor_exists(session, donor_id)
        records = session.query(Application_to_donor).filter(
            Application_to_donor.donor_id == donor_id
        ).all()
        logger.info(f"Application_to_donor records found for donor_id={donor_id}: {len(records)}")
        return [ApplicationToDonorResponse.model_validate(record) for record in records]
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting Application_to_donor by donor: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/application/{application_id}", response_model=List[ApplicationToDonorResponse])
def get_donors_by_application(
    application_id: int,
    session: Session = Depends(get_db_session)
):
    """Получить всех доноров, записанных на конкретный слот"""
    try:
        _verify_application_exists(session, application_id)
        records = session.query(Application_to_donor).filter(
            Application_to_donor.application_id == application_id
        ).all()
        logger.info(f"Application_to_donor records found for application_id={application_id}: {len(records)}")
        return [ApplicationToDonorResponse.model_validate(record) for record in records]
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting Application_to_donor by application: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/{record_id}", response_model=ApplicationToDonorResponse)
def get_application_to_donor(
    record_id: int,
    session: Session = Depends(get_db_session)
):
    """Получить запись по ID"""
    try:
        record = _get_application_to_donor_or_404(session, record_id)
        logger.info(f"Application_to_donor found: id={record.id}")
        return ApplicationToDonorResponse.model_validate(record)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting Application_to_donor: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.put("/{record_id}", response_model=ApplicationToDonorResponse)
def update_application_to_donor(
    record_id: int,
    payload: ApplicationToDonorUpdate,
    session: Session = Depends(get_db_session)
):
    """Обновить запись (в основном статус)"""
    try:
        record = _get_application_to_donor_or_404(session, record_id)
        
        # Проверяем, что хотя бы одно поле обновляется
        if payload.status is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No fields provided for update."
            )
        
        # Обновляем статус
        record.status = payload.status
        
        session.commit()
        session.refresh(record)
        logger.info(f"Application_to_donor updated: id={record.id}")
        return ApplicationToDonorResponse.model_validate(record)
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Error updating Application_to_donor: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application_to_donor(
    record_id: int,
    session: Session = Depends(get_db_session)
):
    """Удалить запись (отменить запись донора на слот)"""
    try:
        record = _get_application_to_donor_or_404(session, record_id)
        logger.info(f"Deleting Application_to_donor: id={record.id}")
        session.delete(record)
        session.commit()
        logger.info(f"Application_to_donor deleted: id={record.id}")
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Error deleting Application_to_donor: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


