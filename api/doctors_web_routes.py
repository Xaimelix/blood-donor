from fastapi import APIRouter, Request, Depends, Form, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import Optional, Union
import logging

from data.doctor import Doctor
from data.donor import Donor
from data.places import Place
from .dependencies import get_db_session, get_or_create_csrf_token, set_session_user, get_current_user_from_session

router = APIRouter()
templates = Jinja2Templates(directory="templates")
logger = logging.getLogger(__name__)


def check_not_donor(request: Request, session: Session) -> Optional[Union[Donor, Doctor]]:
    """Проверка, что пользователь не донор. Используется как dependency для защищенных роутов врачей."""
    current_user = get_current_user_from_session(request, session)
    if current_user:
        user_data = request.session.get("user")
        if user_data and user_data.get("user_type") == "donor":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Доступ запрещен. Эта страница доступна только врачам."
            )
    return current_user

@router.get("/doctors-calendar", response_class=HTMLResponse)
def doctors_calendar(request: Request, session: Session = Depends(get_db_session)):
    """Страница календаря врачей (доступна только врачам)
    Здесь будет отображаться календарь с возможностью выбора даты и времени для открытия ячеек для записи донора на донорство"""
    current_user = check_not_donor(request, session)
    if not current_user or current_user.role != "doctor":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Доступ запрещен. Эта страница доступна только врачам."
        )
    csrf_token = get_or_create_csrf_token(request)
    return templates.TemplateResponse(
        "doctors_calendar.html",
        {
            "request": request,
            "active_page": "doctors_calendar",
            "current_user": current_user,
            "csrf_token": csrf_token
        }
    )


@router.get("/doctors", response_class=HTMLResponse)
def doctors(request: Request, session: Session = Depends(get_db_session)):
    """Страница с информацией для врачей (доступна всем)"""
    current_user = get_current_user_from_session(request, session)
    return templates.TemplateResponse(
        "doctors.html",
        {
            "request": request,
            "active_page": "doctors",
            "current_user": current_user
        }
    )


@router.get("/doctors/register", response_class=HTMLResponse)
def doctor_register_get(
    request: Request,
    session: Session = Depends(get_db_session)
):
    """Страница регистрации врача (доступна всем)"""
    csrf_token = get_or_create_csrf_token(request)
    current_user = get_current_user_from_session(request, session)
    # Получаем список всех мест для выбора
    places_list = session.query(Place).all()
    return templates.TemplateResponse(
        "register_doctor.html",
        {
            "request": request,
            "active_page": "doctors_register",
            "current_user": current_user,
            "csrf_token": csrf_token,
            "places": places_list
        }
    )


@router.post("/doctors/register", response_class=HTMLResponse)
def doctor_register_post(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    phone_number: str = Form(...),
    specialization: str = Form(...),
    place_id: int = Form(...),
    password: str = Form(...),
    session: Session = Depends(get_db_session)
):
    """Обработка формы регистрации врача (доступна всем)"""
    csrf_token = get_or_create_csrf_token(request)
    current_user = get_current_user_from_session(request, session)
    places_list = session.query(Place).all()
    
    try:
        # Проверяем существование места
        place = session.query(Place).filter(Place.id == place_id).one_or_none()
        if not place:
            return templates.TemplateResponse(
                "register_doctor.html",
                {
                    "request": request,
                    "active_page": "doctors_register",
                    "current_user": current_user,
                    "csrf_token": csrf_token,
                    "places": places_list,
                    "error": f"Место с ID {place_id} не найдено"
                },
                status_code=status.HTTP_400_BAD_REQUEST
            )
        
        # Проверяем, не существует ли уже врач с таким email или телефоном
        existing_doctor = session.query(Doctor).filter(
            (Doctor.email == email) | (Doctor.phone_number == phone_number)
        ).one_or_none()
        
        if existing_doctor:
            error_msg = "Врач с таким email уже существует" if existing_doctor.email == email else "Врач с таким номером телефона уже существует"
            return templates.TemplateResponse(
                "register_doctor.html",
                {
                    "request": request,
                    "active_page": "doctors_register",
                    "current_user": current_user,
                    "csrf_token": csrf_token,
                    "places": places_list,
                    "error": error_msg
                },
                status_code=status.HTTP_400_BAD_REQUEST
            )
        
        doctor = Doctor(
            name=name,
            email=email,
            phone_number=phone_number,
            specialization=specialization,
            place_id=place_id
        )
        doctor.set_password(password)
        session.add(doctor)
        session.commit()
        
        set_session_user(request, doctor.id, "doctor")
        return RedirectResponse(url=f"/doctors/profile/{doctor.id}", status_code=status.HTTP_302_FOUND)
    except Exception as e:
        session.rollback()
        current_user = get_current_user_from_session(request, session)
        return templates.TemplateResponse(
            "register_doctor.html",
            {
                "request": request,
                "active_page": "doctors_register",
                "current_user": current_user,
                "csrf_token": csrf_token,
                "places": places_list,
                "error": f"Ошибка при регистрации: {str(e)}"
            },
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@router.get("/doctors/login", response_class=HTMLResponse)
def doctor_login_get(request: Request, session: Session = Depends(get_db_session)):
    """Страница входа для врачей (доступна всем)"""
    csrf_token = get_or_create_csrf_token(request)
    current_user = get_current_user_from_session(request, session)
    return templates.TemplateResponse(
        "login_doctor.html",
        {
            "request": request,
            "active_page": "doctors_login",
            "current_user": current_user,
            "csrf_token": csrf_token
        }
    )


@router.post("/doctors/login", response_class=HTMLResponse)
def doctor_login_post(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    session: Session = Depends(get_db_session)
):
    """Обработка формы входа для врачей (доступна всем)"""
    csrf_token = get_or_create_csrf_token(request)
    doctor = session.query(Doctor).filter(Doctor.email == email).one_or_none()
    if doctor and doctor.check_password(password):
        set_session_user(request, doctor.id, "doctor")
        return RedirectResponse(url=f"/doctors/profile/{doctor.id}", status_code=status.HTTP_302_FOUND)
    else:
        current_user = get_current_user_from_session(request, session)
        return templates.TemplateResponse(
            "login_doctor.html",
            {
                "request": request,
                "active_page": "doctors_login",
                "current_user": current_user,
                "csrf_token": csrf_token,
                "error": "Неверный email или пароль"
            },
            status_code=status.HTTP_401_UNAUTHORIZED
        )


@router.get("/doctors/profile/{doctor_id}", response_class=HTMLResponse)
def doctor_profile(
    request: Request,
    doctor_id: int,
    session: Session = Depends(get_db_session)
):
    """Страница профиля врача (только для врачей, только свой профиль)"""
    # Проверка авторизации
    current_user = get_current_user_from_session(request, session)
    if not current_user or current_user.role != "doctor":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Доступ запрещен. Эта страница доступна только врачам."
        )
    
    # Проверка, что врач может заходить только в свой профиль
    if current_user.id != doctor_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Доступ запрещен"
        )
    
    doctor = session.query(Doctor).filter(Doctor.id == doctor_id).one_or_none()
    if not doctor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Врач не найден"
        )
    
    return templates.TemplateResponse(
        "profile_doctor.html",
        {
            "request": request,
            "active_page": "doctors_profile",
            "doctor_id": doctor_id,
            "doctor": doctor,
            "current_user": current_user
        }
    )
