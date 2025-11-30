from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from typing import List
import logging

from data.places import Place
from schemas import PlaceCreate, PlaceResponse, PlaceUpdate
from .dependencies import get_db_session

router = APIRouter()
logger = logging.getLogger(__name__)


def _get_place_or_404(session: Session, place_id: int) -> Place:
    """Получить место по ID или выбросить 404"""
    place = session.query(Place).filter(Place.id == place_id).one_or_none()
    if place is None:
        logger.warning(f"Place with id '{place_id}' not found.")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Place with id '{place_id}' not found."
        )
    return place


@router.post("/", response_model=PlaceResponse, status_code=status.HTTP_201_CREATED)
def create_place(
    payload: PlaceCreate,
    session: Session = Depends(get_db_session)
):
    """Создать новое место донации"""
    try:
        logger.info(f"Creating place with name={payload.name}, city={payload.city}")
        
        place = Place(
            name=payload.name,
            address=payload.address,
            city=payload.city
        )
        
        session.add(place)
        session.commit()
        session.refresh(place)
        logger.info(f"Place created: id={place.id}")
        return PlaceResponse.model_validate(place)
    except Exception as e:
        session.rollback()
        logger.error(f"Error creating place: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/", response_model=List[PlaceResponse])
def list_places(session: Session = Depends(get_db_session)):
    """Получить список всех мест донации"""
    try:
        places = session.query(Place).all()
        logger.info(f"Places found: {len(places)}")
        return [PlaceResponse.model_validate(place) for place in places]
    except Exception as e:
        logger.error(f"Error getting places: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/city/{city}", response_model=List[PlaceResponse])
def get_places_by_city(
    city: str,
    session: Session = Depends(get_db_session)
):
    """Получить все места донации в конкретном городе"""
    try:
        places = session.query(Place).filter(Place.city == city).all()
        logger.info(f"Places found for city '{city}': {len(places)}")
        return [PlaceResponse.model_validate(place) for place in places]
    except Exception as e:
        logger.error(f"Error getting places by city: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/{place_id}", response_model=PlaceResponse)
def get_place(
    place_id: int,
    session: Session = Depends(get_db_session)
):
    """Получить место донации по ID"""
    try:
        place = _get_place_or_404(session, place_id)
        logger.info(f"Place found: id={place.id}")
        return PlaceResponse.model_validate(place)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting place: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.put("/{place_id}", response_model=PlaceResponse)
def update_place(
    place_id: int,
    payload: PlaceUpdate,
    session: Session = Depends(get_db_session)
):
    """Обновить место донации"""
    try:
        place = _get_place_or_404(session, place_id)
        
        # Проверяем, что хотя бы одно поле обновляется
        has_updates = any([
            payload.name is not None,
            payload.address is not None,
            payload.city is not None
        ])
        
        if not has_updates:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No fields provided for update."
            )
        
        # Обновляем поля, если они предоставлены
        if payload.name is not None:
            place.name = payload.name
        
        if payload.address is not None:
            place.address = payload.address
        
        if payload.city is not None:
            place.city = payload.city
        
        session.commit()
        session.refresh(place)
        logger.info(f"Place updated: id={place.id}")
        return PlaceResponse.model_validate(place)
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Error updating place: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.delete("/{place_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_place(
    place_id: int,
    session: Session = Depends(get_db_session)
):
    """Удалить место донации"""
    try:
        place = _get_place_or_404(session, place_id)
        logger.info(f"Deleting place: id={place.id}")
        session.delete(place)
        session.commit()
        logger.info(f"Place deleted: id={place_id}")
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Error deleting place: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

