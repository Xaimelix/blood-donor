from flask import Blueprint, render_template, request

from data.support_request import SupportRequest
from .dependencies import get_db_session

web_router = Blueprint("web", __name__)


@web_router.get("/")
def index():
    """Главная страница - О Проекте"""
    return render_template("index.html", active_page="index")


@web_router.get("/doctors")
def doctors():
    """Страница с информацией для врачей"""
    return render_template("doctors.html", active_page="doctors")


@web_router.get("/recovery")
def recovery():
    """Страница с информацией о восстановлении после донации"""
    return render_template("recovery.html", active_page="recovery")


@web_router.get("/contacts")
def contacts_get():
    """Страница контактов"""
    return render_template("contacts.html", active_page="contacts")


@web_router.post("/contacts")
def contacts_post():
    """Обработка формы обратной связи с сохранением в БД"""
    session = get_db_session()
    try:
        name = request.form.get("name")
        email = request.form.get("email")
        subject = request.form.get("subject")
        message = request.form.get("message")
        
        support_request = SupportRequest(
            name=name,
            email=email,
            subject=subject,
            message=message
        )
        session.add(support_request)
        session.commit()
        
        return render_template(
            "contacts.html",
            active_page="contacts",
            success=True,
            message="Спасибо! Ваше сообщение отправлено и зарегистрировано."
        )
    except Exception as e:
        session.rollback()
        return render_template(
            "contacts.html",
            active_page="contacts",
            success=False,
            message=f"Произошла ошибка при отправке сообщения: {str(e)}"
        )
    finally:
        session.close()

