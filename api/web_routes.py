from fastapi import APIRouter, Request, Depends, Form, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import date
from typing import Optional

from data.donor import Donor
from data.doctor import Doctor
from data.support_request import SupportRequest
from .dependencies import get_db_session
from data.application import Application
from werkzeug.security import generate_password_hash, check_password_hash

router = APIRouter()
templates = Jinja2Templates(directory="templates")


# Временная заглушка для current_user (позже можно добавить аутентификацию)
def get_current_user(request: Request):
    """Получить текущего пользователя (заглушка)"""
    # TODO: Реализовать аутентификацию через JWT или сессии
    return None


@router.get("/", response_class=HTMLResponse)
def index(request: Request):
    """Главная страница - О Проекте"""
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "active_page": "index",
            "current_user": None
        }
    )


@router.get("/recovery", response_class=HTMLResponse)
def recovery(request: Request):
    """Страница с информацией о восстановлении после донации"""
    return templates.TemplateResponse(
        "recovery.html",
        {
            "request": request,
            "active_page": "recovery",
            "current_user": None
        }
    )


@router.get("/contacts", response_class=HTMLResponse)
def contacts_get(request: Request):
    """Страница контактов"""
    return templates.TemplateResponse(
        "contacts.html",
        {
            "request": request,
            "active_page": "contacts",
            "current_user": None
        }
    )


@router.get("/application_donor", response_class=HTMLResponse)
def application_donor_get(request: Request):
    """Страница заявки на донацию"""
    return templates.TemplateResponse("application_donor.html", {"request": request, "active_page": "application_donor", "current_user": None})


@router.post("/contacts", response_class=HTMLResponse)
def contacts_post(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    subject: str = Form(...),
    message: str = Form(...),
    session: Session = Depends(get_db_session)
):
    """Обработка формы обратной связи с сохранением в БД"""
    try:
        support_request = SupportRequest(
            name=name,
            email=email,
            subject=subject,
            message=message
        )
        session.add(support_request)
        session.commit()
        
        return templates.TemplateResponse(
            "contacts.html",
            {
                "request": request,
                "active_page": "contacts",
                "current_user": None,
                "success": True,
                "message": "Спасибо! Ваше сообщение отправлено и зарегистрировано."
            }
        )
    except Exception as e:
        session.rollback()
        return templates.TemplateResponse(
            "contacts.html",
            {
                "request": request,
                "active_page": "contacts",
                "current_user": None,
                "success": False,
                "message": f"Произошла ошибка при отправке сообщения: {str(e)}"
            }
        )


@router.get("/login", response_class=HTMLResponse)
def login_get(request: Request):
    """Страница входа"""
    return templates.TemplateResponse(
        "login.html",
        {
            "request": request,
            "active_page": "login",
            "current_user": None
        }
    )


@router.post("/login", response_class=HTMLResponse)
def login_post(
    request: Request,
    phone_number: str = Form(...),
    password: str = Form(...),
    session: Session = Depends(get_db_session)
):
    """Обработка формы входа"""
    donor = session.query(Donor).filter(Donor.phone_number == phone_number).one_or_none()
    if donor and donor.check_password(password):
        # TODO: Создать сессию/JWT токен
        return RedirectResponse(url=f"/profile/{donor.id}", status_code=status.HTTP_302_FOUND)
    else:
        return templates.TemplateResponse(
            "login.html",
            {
                "request": request,
                "active_page": "login",
                "current_user": None,
                "error": "Неверный номер телефона или пароль"
            },
            status_code=status.HTTP_401_UNAUTHORIZED
        )


@router.get("/register", response_class=HTMLResponse)
def register_get(request: Request):
    """Страница регистрации"""
    return templates.TemplateResponse(
        "register.html",
        {
            "request": request,
            "active_page": "register",
            "current_user": None
        }
    )


@router.post("/register", response_class=HTMLResponse)
def register_post(
    request: Request,
    password: str = Form(...),
    phone_number: str = Form(...),
    gender: str = Form(...),
    birth_date: str = Form(...),
    session: Session = Depends(get_db_session)
):
    """Обработка формы регистрации"""
    try:
        # Парсим дату из строки
        birth_date_obj = date.fromisoformat(birth_date)
        
        # Проверяем, не существует ли уже донор с таким телефоном
        existing_donor = session.query(Donor).filter(
            Donor.phone_number == phone_number
        ).one_or_none()
        
        if existing_donor:
            return templates.TemplateResponse(
                "register.html",
                {
                    "request": request,
                    "active_page": "register",
                    "current_user": None,
                    "error": "Донор с таким номером телефона уже существует"
                },
                status_code=status.HTTP_400_BAD_REQUEST
            )
        
        donor = Donor(
            phone_number=phone_number,
            gender=gender,
            birth_date=birth_date_obj
        )
        donor.set_password(password)
        session.add(donor)
        session.commit()
        
        return RedirectResponse(url=f"/profile/{donor.id}", status_code=status.HTTP_302_FOUND)
    except ValueError as e:
        return templates.TemplateResponse(
            "register.html",
            {
                "request": request,
                "active_page": "register",
                "current_user": None,
                "error": f"Ошибка формата данных: {str(e)}"
            },
            status_code=status.HTTP_400_BAD_REQUEST
        )
    except Exception as e:
        session.rollback()
        return templates.TemplateResponse(
            "register.html",
            {
                "request": request,
                "active_page": "register",
                "current_user": None,
                "error": str(e)
            },
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@router.get("/profile/{donor_id}", response_class=HTMLResponse)
def profile(request: Request, donor_id: int, session: Session = Depends(get_db_session)):
    """Страница профиля"""
    # TODO: Добавить проверку аутентификации
    donor = session.query(Donor).filter(Donor.id == donor_id).one_or_none()
    if not donor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Донор не найден"
        )
    
    return templates.TemplateResponse(
        "profile.html",
        {
            "request": request,
            "active_page": "profile",
            "donor_id": donor_id,
            "donor": donor,
            "current_user": None
        }
    )


# ========== Роуты для врачей ==========
# Важно: более специфичные роуты должны быть определены ПЕРЕД общим роутом /doctors

@router.get("/doctors/register", response_class=HTMLResponse)
def doctor_register_get(request: Request):
    """Страница регистрации врача"""
    return templates.TemplateResponse(
        "register_doctor.html",
        {
            "request": request,
            "active_page": "doctors_register",
            "current_user": None
        }
    )


@router.post("/doctors/register", response_class=HTMLResponse)
def doctor_register_post(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    phone_number: str = Form(...),
    specialization: str = Form(...),
    password: str = Form(...),
    session: Session = Depends(get_db_session)
):
    """Обработка формы регистрации врача"""
    try:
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
                    "current_user": None,
                    "error": error_msg
                },
                status_code=status.HTTP_400_BAD_REQUEST
            )
        
        doctor = Doctor(
            name=name,
            email=email,
            phone_number=phone_number,
            specialization=specialization
        )
        doctor.set_password(password)
        session.add(doctor)
        session.commit()
        
        return RedirectResponse(url=f"/doctors/profile/{doctor.id}", status_code=status.HTTP_302_FOUND)
    except Exception as e:
        session.rollback()
        return templates.TemplateResponse(
            "register_doctor.html",
            {
                "request": request,
                "active_page": "doctors_register",
                "current_user": None,
                "error": f"Ошибка при регистрации: {str(e)}"
            },
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@router.get("/doctors/login", response_class=HTMLResponse)
def doctor_login_get(request: Request):
    """Страница входа для врачей"""
    return templates.TemplateResponse(
        "login_doctor.html",
        {
            "request": request,
            "active_page": "doctors_login",
            "current_user": None
        }
    )


@router.post("/doctors/login", response_class=HTMLResponse)
def doctor_login_post(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    session: Session = Depends(get_db_session)
):
    """Обработка формы входа для врачей"""
    doctor = session.query(Doctor).filter(Doctor.email == email).one_or_none()
    if doctor and doctor.check_password(password):
        # TODO: Создать сессию/JWT токен
        return RedirectResponse(url=f"/doctors/profile/{doctor.id}", status_code=status.HTTP_302_FOUND)
    else:
        return templates.TemplateResponse(
            "login_doctor.html",
            {
                "request": request,
                "active_page": "doctors_login",
                "current_user": None,
                "error": "Неверный email или пароль"
            },
            status_code=status.HTTP_401_UNAUTHORIZED
        )


@router.get("/doctors/profile/{doctor_id}", response_class=HTMLResponse)
def doctor_profile(request: Request, doctor_id: int, session: Session = Depends(get_db_session)):
    """Страница профиля врача"""
    # TODO: Добавить проверку аутентификации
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
            "current_user": None
        }
    )


@router.get("/doctors", response_class=HTMLResponse)
def doctors(request: Request):
    """Страница с информацией для врачей"""
    return templates.TemplateResponse(
        "doctors.html",
        {
            "request": request,
            "active_page": "doctors",
            "current_user": None
        }
    )
