from fastapi import APIRouter, Request, Depends, Form, HTTPException
from fastapi import status as http_status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import date, datetime
from typing import Optional
import logging
import logging

from data.donor import Donor
from data.doctor import Doctor
from data.support_request import SupportRequest
from data.application import Application
from data.places import Place
from .dependencies import get_db_session, set_auth_cookie, get_current_user_from_cookie
from werkzeug.security import generate_password_hash, check_password_hash

router = APIRouter()
templates = Jinja2Templates(directory="templates")
logger = logging.getLogger(__name__)


def get_current_user(request: Request, session: Session = Depends(get_db_session)):
    """Получить текущего пользователя из cookies"""
    return get_current_user_from_cookie(request, session)


def normalize_phone_number(phone_number: str) -> str:
    """Нормализовать номер телефона (удалить пробелы, дефисы, скобки)"""
    return phone_number.strip().replace(" ", "").replace("-", "").replace("(", "").replace(")", "").replace("+", "")


@router.get("/", response_class=HTMLResponse)
def index(request: Request, session: Session = Depends(get_db_session)):
    """Главная страница - О Проекте"""
    current_user = get_current_user(request, session)
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "active_page": "index",
            "current_user": current_user
        }
    )


@router.get("/recovery", response_class=HTMLResponse)
def recovery(request: Request, session: Session = Depends(get_db_session)):
    """Страница с информацией о восстановлении после донации"""
    current_user = get_current_user(request, session)
    return templates.TemplateResponse(
        "recovery.html",
        {
            "request": request,
            "active_page": "recovery",
            "current_user": current_user
        }
    )


@router.get("/contacts", response_class=HTMLResponse)
def contacts_get(request: Request, session: Session = Depends(get_db_session)):
    """Страница контактов"""
    current_user = get_current_user(request, session)
    return templates.TemplateResponse(
        "contacts.html",
        {
            "request": request,
            "active_page": "contacts",
            "current_user": current_user
        }
    )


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
    current_user = get_current_user(request, session)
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
                "current_user": current_user,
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
                "current_user": current_user,
                "success": False,
                "message": f"Произошла ошибка при отправке сообщения: {str(e)}"
            }
        )


@router.get("/login", response_class=HTMLResponse)
def login_get(request: Request, session: Session = Depends(get_db_session)):
    """Страница входа"""
    current_user = get_current_user(request, session)
    return templates.TemplateResponse(
        "login.html",
        {
            "request": request,
            "active_page": "login",
            "current_user": current_user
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
    # Нормализуем номер телефона для поиска
    phone_number_normalized = normalize_phone_number(phone_number)
    donor = session.query(Donor).filter(Donor.phone_number == phone_number_normalized).one_or_none()
    if donor and donor.check_password(password):
        # Устанавливаем cookie с информацией о пользователе
        response = RedirectResponse(url=f"/profile/{donor.id}", status_code=http_status.HTTP_302_FOUND)
        set_auth_cookie(response, donor.id, "donor")
        return response
    else:
        current_user = get_current_user(request, session)
        return templates.TemplateResponse(
            "login.html",
            {
                "request": request,
                "active_page": "login",
                "current_user": current_user,
                "error": "Неверный номер телефона или пароль"
            },
            status_code=http_status.HTTP_401_UNAUTHORIZED
        )


@router.get("/register", response_class=HTMLResponse)
def register_get(request: Request, session: Session = Depends(get_db_session)):
    """Страница регистрации"""
    current_user = get_current_user(request, session)
    return templates.TemplateResponse(
        "register.html",
        {
            "request": request,
            "active_page": "register",
            "current_user": current_user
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
    form_data = {
        "phone_number": phone_number,
        "gender": gender,
        "birth_date": birth_date
    }
    
    current_user = get_current_user(request, session)
    try:
        # Валидация пароля
        if len(password) < 6:
            return templates.TemplateResponse(
                "register.html",
                {
                    "request": request,
                    "active_page": "register",
                    "current_user": current_user,
                    "error": "Пароль должен содержать минимум 6 символов",
                    "form_data": form_data
                },
                status_code=http_status.HTTP_400_BAD_REQUEST
            )
        
        # Валидация пола
        valid_genders = ["male", "female", "other"]
        if gender not in valid_genders:
            return templates.TemplateResponse(
                "register.html",
                {
                    "request": request,
                    "active_page": "register",
                    "current_user": current_user,
                    "error": f"Недопустимое значение пола. Допустимые значения: {', '.join(valid_genders)}",
                    "form_data": form_data
                },
                status_code=http_status.HTTP_400_BAD_REQUEST
            )
        
        # Валидация и нормализация номера телефона
        phone_number_clean = normalize_phone_number(phone_number)
        if len(phone_number_clean) < 10:
            return templates.TemplateResponse(
                "register.html",
                {
                    "request": request,
                    "active_page": "register",
                    "current_user": current_user,
                    "error": "Номер телефона должен содержать минимум 10 цифр",
                    "form_data": form_data
                },
                status_code=http_status.HTTP_400_BAD_REQUEST
            )
        
        # Парсим дату из строки
        try:
            birth_date_obj = date.fromisoformat(birth_date)
        except ValueError:
            return templates.TemplateResponse(
                "register.html",
                {
                    "request": request,
                    "active_page": "register",
                    "current_user": current_user,
                    "error": "Неверный формат даты рождения. Используйте формат YYYY-MM-DD",
                    "form_data": form_data
                },
                status_code=http_status.HTTP_400_BAD_REQUEST
            )
        
        # Проверка, что дата рождения не в будущем
        today = date.today()
        if birth_date_obj > today:
            return templates.TemplateResponse(
                "register.html",
                {
                    "request": request,
                    "active_page": "register",
                    "current_user": current_user,
                    "error": "Дата рождения не может быть в будущем",
                    "form_data": form_data
                },
                status_code=http_status.HTTP_400_BAD_REQUEST
            )
        
        # Проверяем, не существует ли уже донор с таким телефоном
        existing_donor = session.query(Donor).filter(
            Donor.phone_number == phone_number_clean
        ).one_or_none()
        
        if existing_donor:
            return templates.TemplateResponse(
                "register.html",
                {
                    "request": request,
                    "active_page": "register",
                    "current_user": current_user,
                    "error": "Донор с таким номером телефона уже существует",
                    "form_data": form_data
                },
                status_code=http_status.HTTP_400_BAD_REQUEST
            )
        
        # Создаём донора
        donor = Donor(
            phone_number=phone_number_clean,
            gender=gender,
            birth_date=birth_date_obj
        )
        donor.set_password(password)
        session.add(donor)
        session.commit()
        
        # Устанавливаем cookie с информацией о пользователе
        response = RedirectResponse(url=f"/profile/{donor.id}", status_code=http_status.HTTP_302_FOUND)
        set_auth_cookie(response, donor.id, "donor")
        return response
    except Exception as e:
        session.rollback()
        logger.error(f"Ошибка при регистрации донора: {str(e)}", exc_info=True)
        return templates.TemplateResponse(
            "register.html",
            {
                "request": request,
                "active_page": "register",
                "current_user": current_user,
                "error": f"Произошла ошибка при регистрации. Попробуйте ещё раз.",
                "form_data": form_data
            },
                status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@router.get("/logout", response_class=HTMLResponse)
def logout(request: Request):
    """Выход из системы - очистка cookies"""
    response = RedirectResponse(url="/", status_code=http_status.HTTP_302_FOUND)
    # Удаляем cookie, устанавливая его с истекшим сроком действия
    response.delete_cookie(key="user_auth", httponly=True, secure=True, samesite="lax")
    return response


@router.get("/profile/{donor_id}", response_class=HTMLResponse)
def profile(request: Request, donor_id: int, session: Session = Depends(get_db_session)):
    """Страница профиля"""
    current_user = get_current_user(request, session)
    donor = session.query(Donor).filter(Donor.id == donor_id).one_or_none()
    if not donor:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail="Донор не найден"
        )
    
    return templates.TemplateResponse(
        "profile.html",
        {
            "request": request,
            "active_page": "profile",
            "donor_id": donor_id,
            "donor": donor,
            "current_user": current_user
        }
    )


# ========== Роуты для врачей ==========
# Важно: более специфичные роуты должны быть определены ПЕРЕД общим роутом /doctors

@router.get("/doctors/register", response_class=HTMLResponse)
def doctor_register_get(request: Request, session: Session = Depends(get_db_session)):
    """Страница регистрации врача"""
    current_user = get_current_user(request, session)
    return templates.TemplateResponse(
        "register_doctor.html",
        {
            "request": request,
            "active_page": "doctors_register",
            "current_user": current_user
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
    current_user = get_current_user(request, session)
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
                    "current_user": current_user,
                    "error": error_msg
                },
                status_code=http_status.HTTP_400_BAD_REQUEST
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
        
        # Устанавливаем cookie с информацией о пользователе
        response = RedirectResponse(url=f"/doctors/profile/{doctor.id}", status_code=http_status.HTTP_302_FOUND)
        set_auth_cookie(response, doctor.id, "doctor")
        return response
    except Exception as e:
        session.rollback()
        return templates.TemplateResponse(
            "register_doctor.html",
            {
                "request": request,
                "active_page": "doctors_register",
                "current_user": current_user,
                "error": f"Ошибка при регистрации: {str(e)}"
            },
                status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@router.get("/doctors/login", response_class=HTMLResponse)
def doctor_login_get(request: Request, session: Session = Depends(get_db_session)):
    """Страница входа для врачей"""
    current_user = get_current_user(request, session)
    return templates.TemplateResponse(
        "login_doctor.html",
        {
            "request": request,
            "active_page": "doctors_login",
            "current_user": current_user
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
        # Устанавливаем cookie с информацией о пользователе
        response = RedirectResponse(url=f"/doctors/profile/{doctor.id}", status_code=http_status.HTTP_302_FOUND)
        set_auth_cookie(response, doctor.id, "doctor")
        return response
    else:
        current_user = get_current_user(request, session)
        return templates.TemplateResponse(
            "login_doctor.html",
            {
                "request": request,
                "active_page": "doctors_login",
                "current_user": current_user,
                "error": "Неверный email или пароль"
            },
            status_code=http_status.HTTP_401_UNAUTHORIZED
        )


@router.get("/doctors/profile/{doctor_id}", response_class=HTMLResponse)
def doctor_profile(request: Request, doctor_id: int, session: Session = Depends(get_db_session)):
    """Страница профиля врача"""
    current_user = get_current_user(request, session)
    doctor = session.query(Doctor).filter(Doctor.id == doctor_id).one_or_none()
    if not doctor:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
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


@router.get("/application_donor", response_class=HTMLResponse)
def application_donor_get(
    request: Request,
    donor_id: Optional[int] = None,
    session: Session = Depends(get_db_session)
):
    """Страница заявки на донацию"""
    current_user = get_current_user(request, session)
    try:
        # Получаем список всех врачей и мест для выбора
        doctors_list = session.query(Doctor).all()
        places_list = session.query(Place).all()
        
        return templates.TemplateResponse(
            "application_donor.html",
            {
                "request": request,
                "active_page": "application_donor",
                "donor_id": donor_id,
                "doctors": doctors_list,
                "places": places_list,
                "current_user": current_user
            }
        )
    except Exception as e:
        return templates.TemplateResponse(
            "application_donor.html",
            {
                "request": request,
                "active_page": "application_donor",
                "donor_id": donor_id,
                "doctors": [],
                "places": [],
                "error": f"Ошибка при загрузке данных: {str(e)}",
                "current_user": current_user
            }
        )


@router.post("/application_donor", response_class=HTMLResponse)
def application_donor_post(
    request: Request,
    donor_id: int = Form(...),
    doctor_id: int = Form(...),
    place_id: int = Form(...),
    date_str: str = Form(...),
    time_str: str = Form(...),
    status: str = Form(...),
    session: Session = Depends(get_db_session)
):
    """Обработка формы заявки на донацию"""
    current_user = get_current_user(request, session)
    try:
        # Проверяем существование донора и врача
        donor = session.query(Donor).filter(Donor.id == donor_id).one_or_none()
        if not donor:
            doctors_list = session.query(Doctor).all()
            places_list = session.query(Place).all()
            return templates.TemplateResponse(
                "application_donor.html",
                {
                    "request": request,
                    "active_page": "application_donor",
                    "donor_id": donor_id,
                    "doctors": doctors_list,
                    "places": places_list,
                    "error": f"Донор с ID {donor_id} не найден",
                    "current_user": current_user
                },
                status_code=http_status.HTTP_404_NOT_FOUND
            )
        
        doctor = session.query(Doctor).filter(Doctor.id == doctor_id).one_or_none()
        if not doctor:
            doctors_list = session.query(Doctor).all()
            places_list = session.query(Place).all()
            return templates.TemplateResponse(
                "application_donor.html",
                {
                    "request": request,
                    "active_page": "application_donor",
                    "donor_id": donor_id,
                    "doctors": doctors_list,
                    "places": places_list,
                    "error": f"Врач с ID {doctor_id} не найден",
                    "current_user": current_user
                },
                status_code=http_status.HTTP_404_NOT_FOUND
            )
        
        # Проверяем существование места
        place = session.query(Place).filter(Place.id == place_id).one_or_none()
        if not place:
            doctors_list = session.query(Doctor).all()
            places_list = session.query(Place).all()
            return templates.TemplateResponse(
                "application_donor.html",
                {
                    "request": request,
                    "active_page": "application_donor",
                    "donor_id": donor_id,
                    "doctors": doctors_list,
                    "places": places_list,
                    "error": f"Место с ID {place_id} не найдено",
                    "current_user": current_user
                },
                status_code=http_status.HTTP_404_NOT_FOUND
            )
        
        # Парсим дату и время
        try:
            # Объединяем дату и время в один datetime объект
            date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
            time_obj = datetime.strptime(time_str, "%H:%M").time()
            
            # Создаем datetime объекты для date и time полей
            date_datetime = datetime.combine(date_obj, datetime.min.time())
            time_datetime = datetime.combine(date_obj, time_obj)
            
        except ValueError as e:
            doctors_list = session.query(Doctor).all()
            places_list = session.query(Place).all()
            return templates.TemplateResponse(
                "application_donor.html",
                {
                    "request": request,
                    "active_page": "application_donor",
                    "donor_id": donor_id,
                    "doctors": doctors_list,
                    "places": places_list,
                    "error": f"Ошибка формата даты или времени: {str(e)}",
                    "current_user": current_user
                },
                status_code=http_status.HTTP_400_BAD_REQUEST
            )
        
        # Создаем заявку (только с полями, которые есть в модели Application)
        application = Application(
            status=status,
            place_id=place_id,
            date=date_datetime,
            time=time_datetime
        )
        
        session.add(application)
        session.commit()
        session.refresh(application)
        
        doctors_list = session.query(Doctor).all()
        places_list = session.query(Place).all()
        return templates.TemplateResponse(
            "application_donor.html",
            {
                "request": request,
                "active_page": "application_donor",
                "donor_id": donor_id,
                "doctors": doctors_list,
                "places": places_list,
                "success": f"Заявка успешно создана! Номер заявки: {application.id}",
                "current_user": current_user
            }
        )
    except Exception as e:
        session.rollback()
        doctors_list = session.query(Doctor).all()
        places_list = session.query(Place).all()
        return templates.TemplateResponse(
            "application_donor.html",
            {
                "request": request,
                "active_page": "application_donor",
                "donor_id": donor_id if 'donor_id' in locals() else None,
                "doctors": doctors_list,
                "places": places_list,
                "error": f"Ошибка при создании заявки: {str(e)}",
                "current_user": current_user
            },
                status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@router.get("/doctors", response_class=HTMLResponse)
def doctors(request: Request, session: Session = Depends(get_db_session)):
    """Страница с информацией для врачей"""
    current_user = get_current_user(request, session)
    return templates.TemplateResponse(
        "doctors.html",
        {
            "request": request,
            "active_page": "doctors",
            "current_user": current_user
        }
    )
