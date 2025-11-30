from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from typing import List
import logging

from data.places_to_doctors import PlacesToDoctors
from data.places import Place
from data.doctor import Doctor
from schemas import PlacesToDoctorsCreate, PlacesToDoctorsResponse
from .dependencies import get_db_session

router = APIRouter()
logger = logging.getLogger(__name__)


def _verify_place_exists(session: Session, place_id: int) -> None:
    """Проверить, что место существует"""
    place = session.query(Place).filter(Place.id == place_id).one_or_none()
    if place is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Place with id '{place_id}' not found."
        )


def _verify_doctor_exists(session: Session, doctor_id: int) -> None:
    """Проверить, что врач существует"""
    doctor = session.query(Doctor).filter(Doctor.id == doctor_id).one_or_none()
    if doctor is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Doctor with id '{doctor_id}' not found."
        )


def _get_places_to_doctors_or_404(session: Session, place_id: int, doctor_id: int) -> PlacesToDoctors:
    """Получить связь между местом и врачом или выбросить 404"""
    relation = session.query(PlacesToDoctors).filter(
        PlacesToDoctors.place_id == place_id,
        PlacesToDoctors.doctor_id == doctor_id
    ).one_or_none()
    if relation is None:
        logger.warning(f"PlacesToDoctors with place_id '{place_id}' and doctor_id '{doctor_id}' not found.")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Relation between place_id '{place_id}' and doctor_id '{doctor_id}' not found."
        )
    return relation


@router.post("/", response_model=PlacesToDoctorsResponse, status_code=status.HTTP_201_CREATED)
def create_places_to_doctors(
    payload: PlacesToDoctorsCreate,
    session: Session = Depends(get_db_session)
):
    """Создать связь между местом донации и врачом"""
    try:
        logger.info(f"Creating PlacesToDoctors relation: place_id={payload.place_id}, doctor_id={payload.doctor_id}")
        
        # Проверяем существование места и врача
        _verify_place_exists(session, payload.place_id)
        _verify_doctor_exists(session, payload.doctor_id)
        
        # Проверяем, не существует ли уже такая связь
        existing_relation = session.query(PlacesToDoctors).filter(
            PlacesToDoctors.place_id == payload.place_id,
            PlacesToDoctors.doctor_id == payload.doctor_id
        ).one_or_none()
        
        if existing_relation is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Relation between place_id '{payload.place_id}' and doctor_id '{payload.doctor_id}' already exists."
            )
        
        relation = PlacesToDoctors(
            place_id=payload.place_id,
            doctor_id=payload.doctor_id
        )
        
        session.add(relation)
        session.commit()
        session.refresh(relation)
        logger.info(f"PlacesToDoctors relation created: place_id={relation.place_id}, doctor_id={relation.doctor_id}")
        return PlacesToDoctorsResponse.model_validate(relation)
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Error creating PlacesToDoctors relation: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/", response_model=List[PlacesToDoctorsResponse])
def list_places_to_doctors(session: Session = Depends(get_db_session)):
    """Получить список всех связей между местами и врачами"""
    try:
        relations = session.query(PlacesToDoctors).all()
        logger.info(f"PlacesToDoctors relations found: {len(relations)}")
        return [PlacesToDoctorsResponse.model_validate(relation) for relation in relations]
    except Exception as e:
        logger.error(f"Error getting PlacesToDoctors relations: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/place/{place_id}", response_model=List[PlacesToDoctorsResponse])
def get_doctors_by_place(
    place_id: int,
    session: Session = Depends(get_db_session)
):
    """Получить всех врачей для конкретного места донации"""
    try:
        _verify_place_exists(session, place_id)
        relations = session.query(PlacesToDoctors).filter(
            PlacesToDoctors.place_id == place_id
        ).all()
        logger.info(f"PlacesToDoctors relations found for place_id={place_id}: {len(relations)}")
        return [PlacesToDoctorsResponse.model_validate(relation) for relation in relations]
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting PlacesToDoctors by place: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/doctor/{doctor_id}", response_model=List[PlacesToDoctorsResponse])
def get_places_by_doctor(
    doctor_id: int,
    session: Session = Depends(get_db_session)
):
    """Получить все места донации для конкретного врача"""
    try:
        _verify_doctor_exists(session, doctor_id)
        relations = session.query(PlacesToDoctors).filter(
            PlacesToDoctors.doctor_id == doctor_id
        ).all()
        logger.info(f"PlacesToDoctors relations found for doctor_id={doctor_id}: {len(relations)}")
        return [PlacesToDoctorsResponse.model_validate(relation) for relation in relations]
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting PlacesToDoctors by doctor: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/{place_id}/{doctor_id}", response_model=PlacesToDoctorsResponse)
def get_places_to_doctors(
    place_id: int,
    doctor_id: int,
    session: Session = Depends(get_db_session)
):
    """Получить конкретную связь между местом и врачом"""
    try:
        relation = _get_places_to_doctors_or_404(session, place_id, doctor_id)
        logger.info(f"PlacesToDoctors relation found: place_id={relation.place_id}, doctor_id={relation.doctor_id}")
        return PlacesToDoctorsResponse.model_validate(relation)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting PlacesToDoctors relation: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.delete("/{place_id}/{doctor_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_places_to_doctors(
    place_id: int,
    doctor_id: int,
    session: Session = Depends(get_db_session)
):
    """Удалить связь между местом и врачом"""
    try:
        relation = _get_places_to_doctors_or_404(session, place_id, doctor_id)
        logger.info(f"Deleting PlacesToDoctors relation: place_id={relation.place_id}, doctor_id={relation.doctor_id}")
        session.delete(relation)
        session.commit()
        logger.info(f"PlacesToDoctors relation deleted: place_id={place_id}, doctor_id={doctor_id}")
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Error deleting PlacesToDoctors relation: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

