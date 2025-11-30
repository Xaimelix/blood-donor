from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from typing import List, Optional
import logging

from data.telegram_bridge import TelegramBridge
from data.donor import Donor
from schemas import TelegramBridgeCreate, TelegramBridgeResponse, TelegramBridgeUpdate
from .dependencies import get_db_session

router = APIRouter()
logger = logging.getLogger(__name__)


def _get_telegram_bridge_or_404(session: Session, telegram_id: int) -> TelegramBridge:
    """Получить связку Telegram по ID или выбросить 404"""
    bridge = session.query(TelegramBridge).filter(
        TelegramBridge.telegram_id == telegram_id
    ).one_or_none()
    if bridge is None:
        logger.warning(f"TelegramBridge with telegram_id '{telegram_id}' not found.")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"TelegramBridge with telegram_id '{telegram_id}' not found."
        )
    return bridge


def _verify_donor_exists(session: Session, donor_id: int) -> None:
    """Проверить, что донор существует"""
    donor = session.query(Donor).filter(Donor.id == donor_id).one_or_none()
    if donor is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Donor with id '{donor_id}' not found."
        )


@router.post("/", response_model=TelegramBridgeResponse, status_code=status.HTTP_201_CREATED)
def create_telegram_bridge(
    payload: TelegramBridgeCreate,
    session: Session = Depends(get_db_session)
):
    """Создать новую связку Telegram"""
    try:
        logger.info(f"Creating TelegramBridge with telegram_id={payload.telegram_id}, donor_id={payload.donor_id}")
        
        # Проверяем, не существует ли уже связка с таким telegram_id
        existing_bridge = session.query(TelegramBridge).filter(
            TelegramBridge.telegram_id == payload.telegram_id
        ).one_or_none()
        
        if existing_bridge is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"TelegramBridge with telegram_id '{payload.telegram_id}' already exists."
            )
        
        # Проверяем существование донора, если указан
        if payload.donor_id is not None:
            _verify_donor_exists(session, payload.donor_id)
        
        bridge = TelegramBridge(
            telegram_id=payload.telegram_id,
            donor_id=payload.donor_id
        )
        
        session.add(bridge)
        session.commit()
        session.refresh(bridge)
        logger.info(f"TelegramBridge created: telegram_id={bridge.telegram_id}")
        return TelegramBridgeResponse.model_validate(bridge)
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Error creating TelegramBridge: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/", response_model=List[TelegramBridgeResponse])
def list_telegram_bridges(session: Session = Depends(get_db_session)):
    """Получить список всех связок Telegram"""
    try:
        bridges = session.query(TelegramBridge).all()
        logger.info(f"TelegramBridges found: {len(bridges)}")
        return [TelegramBridgeResponse.model_validate(bridge) for bridge in bridges]
    except Exception as e:
        logger.error(f"Error getting TelegramBridges: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/donor/{donor_id}", response_model=Optional[TelegramBridgeResponse])
def get_telegram_bridge_by_donor(
    donor_id: int,
    session: Session = Depends(get_db_session)
):
    """Получить связку Telegram для конкретного донора (один донор - один аккаунт)"""
    try:
        _verify_donor_exists(session, donor_id)
        bridge = session.query(TelegramBridge).filter(
            TelegramBridge.donor_id == donor_id
        ).one_or_none()
        if bridge is None:
            logger.info(f"No TelegramBridge found for donor_id={donor_id}")
            return None
        logger.info(f"TelegramBridge found for donor_id={donor_id}: telegram_id={bridge.telegram_id}")
        return TelegramBridgeResponse.model_validate(bridge)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting TelegramBridge by donor: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/{telegram_id}", response_model=TelegramBridgeResponse)
def get_telegram_bridge(
    telegram_id: int,
    session: Session = Depends(get_db_session)
):
    """Получить связку Telegram по telegram_id"""
    try:
        bridge = _get_telegram_bridge_or_404(session, telegram_id)
        logger.info(f"TelegramBridge found: telegram_id={bridge.telegram_id}")
        return TelegramBridgeResponse.model_validate(bridge)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting TelegramBridge: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.put("/{telegram_id}", response_model=TelegramBridgeResponse)
def update_telegram_bridge(
    telegram_id: int,
    payload: TelegramBridgeUpdate,
    session: Session = Depends(get_db_session)
):
    """Обновить связку Telegram"""
    try:
        bridge = _get_telegram_bridge_or_404(session, telegram_id)
        
        # Проверяем, что хотя бы одно поле обновляется
        if payload.donor_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No fields provided for update."
            )
        
        # Проверяем существование донора, если указан
        if payload.donor_id is not None:
            _verify_donor_exists(session, payload.donor_id)
            bridge.donor_id = payload.donor_id
        
        session.commit()
        session.refresh(bridge)
        logger.info(f"TelegramBridge updated: telegram_id={bridge.telegram_id}")
        return TelegramBridgeResponse.model_validate(bridge)
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Error updating TelegramBridge: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.delete("/{telegram_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_telegram_bridge(
    telegram_id: int,
    session: Session = Depends(get_db_session)
):
    """Удалить связку Telegram"""
    try:
        bridge = _get_telegram_bridge_or_404(session, telegram_id)
        logger.info(f"Deleting TelegramBridge: telegram_id={bridge.telegram_id}")
        session.delete(bridge)
        session.commit()
        logger.info(f"TelegramBridge deleted: telegram_id={telegram_id}")
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Error deleting TelegramBridge: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

