# api/users.py DO NOT USE THIS FILE, SAVED FOR LEGACY SUPPORT
from flask import Blueprint, request, jsonify, abort, make_response
from data.user import User
from schemas import UserCreate, UserResponse
from api.dependencies import get_db_session

router = Blueprint("users", __name__, url_prefix="/users")


def _get_user_or_404(session, user_id: int) -> User:
    user = session.query(User).filter(User.id == user_id).one_or_none()
    if user is None:
        response = make_response(jsonify({"error": f"User with id '{user_id}' not found."}), 404)
        abort(response)
    return user


@router.post("/")
def register_user():
    """Зарегистрировать нового пользователя"""
    session = get_db_session()
    try:
        payload = UserCreate.model_validate(request.get_json())
        
        # Проверяем, не существует ли уже пользователь с таким телефоном
        existing_user = session.query(User).filter(
            User.phone_number == payload.phone_number
        ).one_or_none()
        
        if existing_user:
            response = make_response(jsonify({"error": f"User with phone number '{payload.phone_number}' already exists."}), 409)
            abort(response)
        
        user = User(
            name=payload.name,
            gender=payload.gender.value,
            birth_date=payload.birth_date,
            phone_number=payload.phone_number,
            is_doc=payload.is_doc
        )
        session.add(user)
        session.commit()
        session.refresh(user)
        return jsonify(UserResponse.model_validate(user).model_dump()), 201
    except Exception as e:
        session.rollback()
        response = make_response(jsonify({"error": str(e)}), 500)
        abort(response)
    finally:
        session.close()


@router.get("/<int:user_id>")
def get_user(user_id: int):
    """Получить данные пользователя по ID"""
    session = get_db_session()
    try:
        user = _get_user_or_404(session, user_id)
        return jsonify(UserResponse.model_validate(user).model_dump())
    except Exception as e:
        response = make_response(jsonify({"error": str(e)}), 404)
        abort(response)
    finally:
        session.close()


@router.get("/")
def list_users():
    """Получить список всех пользователей"""
    session = get_db_session()
    try:
        users = session.query(User).all()
        return jsonify([UserResponse.model_validate(user).model_dump() for user in users])
    except Exception as e:
        response = make_response(jsonify({"error": str(e)}), 500)
        abort(response)
    finally:
        session.close()


@router.delete("/<int:user_id>")
def delete_user(user_id: int):
    """Удалить пользователя"""
    session = get_db_session()
    try:
        user = _get_user_or_404(session, user_id)
        session.delete(user)
        session.commit()
        return "", 204
    except Exception as e:
        session.rollback()
        response = make_response(jsonify({"error": str(e)}), 500)
        abort(response)
    finally:
        session.close()