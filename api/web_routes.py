from flask import Blueprint, render_template, request
from flask import redirect, url_for
from data.donor import Donor
from data.support_request import SupportRequest
from .dependencies import get_db_session
from flask_login import login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

web_router = Blueprint("web", __name__)


@web_router.get("/")
def index():
    """Главная страница - О Проекте"""
    return render_template("index.html", active_page="index", current_user=current_user)


@web_router.get("/doctors")
def doctors():
    """Страница с информацией для врачей"""
    return render_template("doctors.html", active_page="doctors", current_user=current_user)


@web_router.get("/recovery")
def recovery():
    """Страница с информацией о восстановлении после донации"""
    return render_template("recovery.html", active_page="recovery", current_user=current_user)


@web_router.get("/contacts")
def contacts_get():
    """Страница контактов"""
    return render_template("contacts.html", active_page="contacts", current_user=current_user)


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
            current_user=current_user,
            success=True,
            message="Спасибо! Ваше сообщение отправлено и зарегистрировано."
        )
    except Exception as e:
        session.rollback()
        return render_template(
            "contacts.html",
            active_page="contacts",
            current_user=current_user,
            success=False,
            message=f"Произошла ошибка при отправке сообщения: {str(e)}"
        )
    finally:
        session.close()


@web_router.get("/login")
def login_get():
    """Обработка формы входа"""
    return render_template("login.html", active_page="login", current_user=current_user)


@web_router.get("/register")
def register_get():
    """Страница регистрации"""
    return render_template("register.html", active_page="register", current_user=current_user)


@web_router.post("/register")
def register_post():
    """Обработка формы регистрации"""
    session = get_db_session()
    donor_code = request.form.get("donor_code")
    password = request.form.get("password")
    phone_number = request.form.get("phone_number")
    gender = request.form.get("gender")
    birth_date = request.form.get("birth_date")
    
    try:
        donor = Donor(donor_code=donor_code, password=generate_password_hash(password), phone_number=phone_number, gender=gender, birth_date=birth_date)
        session.add(donor)
        session.commit()
        return redirect(url_for("web.profile", donor_code=donor_code))
    except Exception as e:
        session.rollback()
        return render_template("register.html", active_page="register", current_user=current_user, error=str(e))
    finally:
        session.close()


@web_router.post("/login")
def login_post():
    """Обработка формы входа"""
    session = get_db_session()
    phone_number = request.form.get("phone_number")
    password = request.form.get("password")
    donor = session.query(Donor).filter(Donor.phone_number == phone_number).one_or_none()
    if donor and check_password_hash(donor.password, password):
        return redirect(url_for("web.profile", phone_number=phone_number))
    else:
        return render_template("login.html", active_page="login", current_user=current_user, error="Неверный номер телефона или пароль"), 401


@web_router.get("/profile/<donor_code>")
@login_required
def profile(donor_code):
    """Страница профиля"""
    return render_template("profile.html", active_page="profile", donor_code=donor_code, current_user=current_user)
