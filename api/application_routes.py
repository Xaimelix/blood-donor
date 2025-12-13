from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from typing import List
import logging

from data.application import Application
from data.places import Place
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


def _verify_place_exists(session: Session, place_id: int) -> None:
    """Проверить, что место существует"""
    place = session.query(Place).filter(Place.id == place_id).one_or_none()
    if place is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Place with id '{place_id}' not found."
        )


@router.post("/", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED)
def create_application(
    payload: ApplicationCreate,
    session: Session = Depends(get_db_session)
):
    """Создать новую заявку на донорство"""
    try:
        logger.info(f"Creating application for place_id={payload.place_id}")
        
        # Проверяем существование места
        _verify_place_exists(session, payload.place_id)
        
        application = Application(
            place_id=payload.place_id,
            status=payload.status,
            date=payload.date,
            time=payload.time,
            type=payload.type
        )
        
        # Логирование для отладки
        logger.info(f"Creating application with date={payload.date}, time={payload.time}")
        
        session.add(application)
        session.commit()
        session.refresh(application)
        
        # Логирование после сохранения
        logger.info(f"Application created: id={application.id}, date={application.date}, time={application.time}")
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


# Важно: более специфичные роуты должны быть определены ПЕРЕД общими параметризованными роутами
@router.get("/place/{place_id}", response_model=List[ApplicationResponse])
def get_applications_by_place(
    place_id: int,
    session: Session = Depends(get_db_session)
):
    """Получить все заявки для конкретного места"""
    try:
        _verify_place_exists(session, place_id)
        applications = session.query(Application).filter(Application.place_id == place_id).all()
        logger.info(f"Applications found for place_id={place_id}: {len(applications)}")
        return [ApplicationResponse.model_validate(app) for app in applications]
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting applications by place: {str(e)}", exc_info=True)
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
            payload.place_id is not None,
            payload.status is not None,
            payload.date is not None,
            payload.time is not None,
            payload.type is not None
        ])
        
        if not has_updates:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No fields provided for update."
            )
        
        # Обновляем поля, если они предоставлены
        if payload.place_id is not None:
            _verify_place_exists(session, payload.place_id)
            application.place_id = payload.place_id
        
        if payload.status is not None:
            application.status = payload.status
        
        if payload.date is not None:
            application.date = payload.date
        
        if payload.time is not None:
            application.time = payload.time
        
        if payload.type is not None:
            application.type = payload.type
        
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

@router.get("/date/{date}", response_model=List[ApplicationResponse])
def get_applications_by_date(date: str, session: Session = Depends(get_db_session)):
    """Получить заявки по дате"""
    try:
        from datetime import datetime, timedelta
        from sqlalchemy import func

        # Парсим только дату (yyyy-mm-dd)
        date_obj = datetime.strptime(date, "%Y-%m-%d").date()
        
        # Фильтруем заявки по дате (сравниваем только дату, без времени)
        # Используем func.date() для извлечения даты из datetime поля
        applications = session.query(Application).filter(
            func.date(Application.date) == date_obj
        ).all()
        
        # Логирование для отладки
        logger.info(f"Searching applications for date {date} (date_obj: {date_obj})")
        logger.info(f"Found {len(applications)} applications")
        for app in applications:
            logger.debug(f"Application ID {app.id}: date={app.date}, time={app.time}")
        return [ApplicationResponse.model_validate(app) for app in applications]
    except ValueError as e:
        logger.error(f"Invalid date format: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid date format. Expected yyyy-mm-dd, got: {date}"
        )
    except Exception as e:
        logger.error(f"Error getting applications by date: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
    