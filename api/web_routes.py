from fastapi import APIRouter, Request, Depends, Form, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import date, datetime
from typing import Optional
import logging

from data.donor import Donor
from data.support_request import SupportRequest
from data.application import Application
from data.places import Place
from .dependencies import get_db_session, get_or_create_csrf_token, set_session_user, get_current_user_from_session, clear_session
from werkzeug.security import generate_password_hash, check_password_hash

router = APIRouter()
templates = Jinja2Templates(directory="templates")
logger = logging.getLogger(__name__)


def normalize_phone_number(phone_number: str) -> str:
    """Нормализовать номер телефона (удалить пробелы, дефисы, скобки)"""
    return phone_number.strip().replace(" ", "").replace("-", "").replace("(", "").replace(")", "").replace("+", "")


@router.get("/", response_class=HTMLResponse)
def index(request: Request, session: Session = Depends(get_db_session)):
    """Главная страница - О Проекте"""
    current_user = get_current_user_from_session(request, session)
    csrf_token = get_or_create_csrf_token(request)
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "active_page": "index",
            "current_user": current_user,
            "csrf_token": csrf_token
        }
    )


# @router.get("/recovery", response_class=HTMLResponse)
# def recovery(request: Request, session: Session = Depends(get_db_session)):
#     """Страница с информацией о восстановлении после донации"""
#     current_user = get_current_user_from_session(request, session)
#     return templates.TemplateResponse(
#         "recovery.html",
#         {
#             "request": request,
#             "active_page": "recovery",
#             "current_user": current_user
#         }
#     )


@router.get("/contacts", response_class=HTMLResponse)
def contacts_get(request: Request, session: Session = Depends(get_db_session)):
    """Страница контактов"""
    csrf_token = get_or_create_csrf_token(request)
    current_user = get_current_user_from_session(request, session)
    return templates.TemplateResponse(
        "contacts.html",
        {
            "request": request,
            "active_page": "contacts",
            "current_user": current_user,
            "csrf_token": csrf_token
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
    csrf_token = get_or_create_csrf_token(request)
    try:
        support_request = SupportRequest(
            name=name,
            email=email,
            subject=subject,
            message=message
        )
        session.add(support_request)
        session.commit()
        
        current_user = get_current_user_from_session(request, session)
        return templates.TemplateResponse(
            "contacts.html",
            {
                "request": request,
                "active_page": "contacts",
                "current_user": current_user,
                "csrf_token": csrf_token,
                "success": True,
                "message": "Спасибо! Ваше сообщение отправлено и зарегистрировано."
            }
        )
    except Exception as e:
        session.rollback()
        current_user = get_current_user_from_session(request, session)
        return templates.TemplateResponse(
            "contacts.html",
            {
                "request": request,
                "active_page": "contacts",
                "current_user": current_user,
                "csrf_token": csrf_token,
                "success": False,
                "message": f"Произошла ошибка при отправке сообщения: {str(e)}"
            }
        )


@router.get("/login", response_class=HTMLResponse)
def login_get(request: Request, session: Session = Depends(get_db_session)):
    """Страница входа"""
    csrf_token = get_or_create_csrf_token(request)
    current_user = get_current_user_from_session(request, session)
    return templates.TemplateResponse(
        "login.html",
        {
            "request": request,
            "active_page": "login",
            "current_user": current_user,
            "csrf_token": csrf_token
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
    csrf_token = get_or_create_csrf_token(request)
    # Нормализуем номер телефона для поиска
    phone_number_normalized = normalize_phone_number(phone_number)
    donor = session.query(Donor).filter(Donor.phone_number == phone_number_normalized).one_or_none()
    if donor and donor.check_password(password):
        set_session_user(request, donor.id, "donor")
        return RedirectResponse(url=f"/profile/{donor.id}", status_code=status.HTTP_302_FOUND)
    else:
        current_user = get_current_user_from_session(request, session)
        return templates.TemplateResponse(
            "login.html",
            {
                "request": request,
                "active_page": "login",
                "current_user": current_user,
                "csrf_token": csrf_token,
                "error": "Неверный номер телефона или пароль"
            },
            status_code=status.HTTP_401_UNAUTHORIZED
        )


@router.get("/register", response_class=HTMLResponse)
def register_get(request: Request, session: Session = Depends(get_db_session)):
    """Страница регистрации"""
    csrf_token = get_or_create_csrf_token(request)
    current_user = get_current_user_from_session(request, session)
    return templates.TemplateResponse(
        "register.html",
        {
            "request": request,
            "active_page": "register",
            "current_user": current_user,
            "csrf_token": csrf_token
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
    csrf_token = get_or_create_csrf_token(request)
    form_data = {
        "phone_number": phone_number,
        "gender": gender,
        "birth_date": birth_date
    }
    
    current_user = get_current_user_from_session(request, session)
    try:
        # Валидация пароля
        if len(password) < 6:
            return templates.TemplateResponse(
                "register.html",
                {
                    "request": request,
                    "active_page": "register",
                    "current_user": current_user,
                    "csrf_token": csrf_token,
                    "error": "Пароль должен содержать минимум 6 символов",
                    "form_data": form_data
                },
                status_code=status.HTTP_400_BAD_REQUEST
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
                    "csrf_token": csrf_token,
                    "error": f"Недопустимое значение пола. Допустимые значения: {', '.join(valid_genders)}",
                    "form_data": form_data
                },
                status_code=status.HTTP_400_BAD_REQUEST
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
                    "csrf_token": csrf_token,
                    "error": "Номер телефона должен содержать минимум 10 цифр",
                    "form_data": form_data
                },
                status_code=status.HTTP_400_BAD_REQUEST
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
                    "csrf_token": csrf_token,
                    "error": "Неверный формат даты рождения. Используйте формат YYYY-MM-DD",
                    "form_data": form_data
                },
                status_code=status.HTTP_400_BAD_REQUEST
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
                    "csrf_token": csrf_token,
                    "error": "Дата рождения не может быть в будущем",
                    "form_data": form_data
                },
                status_code=status.HTTP_400_BAD_REQUEST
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
                    "csrf_token": csrf_token,
                    "error": "Донор с таким номером телефона уже существует",
                    "form_data": form_data
                },
                status_code=status.HTTP_400_BAD_REQUEST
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
        
        set_session_user(request, donor.id, "donor")
        return RedirectResponse(url=f"/profile/{donor.id}", status_code=status.HTTP_302_FOUND)
    except Exception as e:
        session.rollback()
        logger.error(f"Ошибка при регистрации донора: {str(e)}", exc_info=True)
        current_user = get_current_user_from_session(request, session)
        return templates.TemplateResponse(
            "register.html",
            {
                "request": request,
                "active_page": "register",
                "current_user": current_user,
                "csrf_token": csrf_token,
                "error": f"Произошла ошибка при регистрации. Попробуйте ещё раз.",
                "form_data": form_data
            },
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@router.post("/logout", response_class=HTMLResponse)
def logout(
    request: Request,
    csrf_token: str = Form(None),
    session: Session = Depends(get_db_session)
):
    """Выход из системы"""
    # CSRF проверка не обязательна для logout, но можно добавить если нужно
    clear_session(request)
    return RedirectResponse(url="/", status_code=status.HTTP_302_FOUND)


@router.get("/profile/{donor_id}", response_class=HTMLResponse)
def profile(request: Request, donor_id: int, session: Session = Depends(get_db_session)):
    """Страница профиля"""
    # Проверка аутентификации
    current_user = get_current_user_from_session(request, session)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Требуется авторизация"
        )
    
    # Проверка, что пользователь может заходить только в свой профиль
    if current_user.id != donor_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Доступ запрещен"
        )
    
    donor = session.query(Donor).filter(Donor.id == donor_id).one_or_none()
    if not donor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Донор не найден"
        )
    
    csrf_token = get_or_create_csrf_token(request)
    return templates.TemplateResponse(
        "profile.html",
        {
            "request": request,
            "active_page": "profile",
            "donor_id": donor_id,
            "donor": donor,
            "current_user": current_user,
            "csrf_token": csrf_token
        }
    )


@router.get("/application_donor", response_class=HTMLResponse)
def application_donor_get(
    request: Request,
    session: Session = Depends(get_db_session)
):
    """Страница заявки на донацию"""
    try:
        csrf_token = get_or_create_csrf_token(request)
        current_user = get_current_user_from_session(request, session)
        # Получаем список всех мест для выбора
        places_list = session.query(Place).all()
        
        return templates.TemplateResponse(
            "application_donor.html",
            {
                "request": request,
                "active_page": "application_donor",
                "places": places_list,
                "current_user": current_user,
                "csrf_token": csrf_token
            }
        )
    except Exception as e:
        csrf_token = get_or_create_csrf_token(request)
        current_user = get_current_user_from_session(request, session)
        return templates.TemplateResponse(
            "application_donor.html",
            {
                "request": request,
                "active_page": "application_donor",
                "places": [],
                "csrf_token": csrf_token,
                "error": f"Ошибка при загрузке данных: {str(e)}",
                "current_user": current_user
            }
        )


@router.post("/application_donor", response_class=HTMLResponse)
def application_donor_post(
    request: Request,
    place_id: int = Form(...),
    date: str = Form(...),
    time: str = Form(...),
    application_status: str = Form(..., alias="status"),
    type: str = Form("кровь"),  # Тип донации, по умолчанию "кровь"
    session: Session = Depends(get_db_session)
):
    """Обработка формы заявки на донацию"""
    csrf_token = get_or_create_csrf_token(request)
    current_user = get_current_user_from_session(request, session)
    try:
        # Проверяем существование места
        place = session.query(Place).filter(Place.id == place_id).one_or_none()
        if not place:
            places_list = session.query(Place).all()
            return templates.TemplateResponse(
                "application_donor.html",
                {
                    "request": request,
                    "active_page": "application_donor",
                    "places": places_list,
                    "csrf_token": csrf_token,
                    "error": f"Место с ID {place_id} не найдено",
                    "current_user": current_user
                },
                status_code=status.HTTP_404_NOT_FOUND
            )
        
        # Парсим дату и время
        try:
            from datetime import time as dt_time
            # Парсим дату и время
            date_obj = datetime.strptime(date, "%Y-%m-%d").date()
            time_obj = datetime.strptime(time, "%H:%M").time()
            
            # Создаем datetime объекты для date и time полей модели
            # date - дата донации (начало дня)
            date_datetime = datetime.combine(date_obj, dt_time.min)
            # time - дата и время донации (объединенные)
            time_datetime = datetime.combine(date_obj, time_obj)
            
        except ValueError as e:
            places_list = session.query(Place).all()
            return templates.TemplateResponse(
                "application_donor.html",
                {
                    "request": request,
                    "active_page": "application_donor",
                    "places": places_list,
                    "csrf_token": csrf_token,
                    "error": f"Ошибка формата даты или времени: {str(e)}",
                    "current_user": current_user
                },
                status_code=status.HTTP_400_BAD_REQUEST
            )
        
        # Валидация типа донации
        valid_types = ["плазма", "кровь", "плазма+кровь"]
        if type not in valid_types:
            places_list = session.query(Place).all()
            return templates.TemplateResponse(
                "application_donor.html",
                {
                    "request": request,
                    "active_page": "application_donor",
                    "places": places_list,
                    "csrf_token": csrf_token,
                    "error": f"Недопустимый тип донации. Допустимые значения: {', '.join(valid_types)}",
                    "current_user": current_user
                },
                status_code=status.HTTP_400_BAD_REQUEST
            )
        
        # Создаем заявку
        application = Application(
            place_id=place_id,
            status=application_status,
            date=date_datetime,
            time=time_datetime,
            type=type
        )
        
        session.add(application)
        session.commit()
        session.refresh(application)
        
        places_list = session.query(Place).all()
        return templates.TemplateResponse(
            "application_donor.html",
            {
                "request": request,
                "active_page": "application_donor",
                "places": places_list,
                "csrf_token": csrf_token,
                "success": f"Заявка успешно создана! Номер заявки: {application.id}",
                "current_user": current_user
            }
        )
    except Exception as e:
        session.rollback()
        places_list = session.query(Place).all()
        return templates.TemplateResponse(
            "application_donor.html",
            {
                "request": request,
                "active_page": "application_donor",
                "places": places_list,
                "csrf_token": csrf_token,
                "error": f"Ошибка при создании заявки: {str(e)}",
                "current_user": current_user
            },
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
