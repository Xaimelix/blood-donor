from contextlib import asynccontextmanager
import os
from fastapi import FastAPI, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates

from .donors_routes import router as donors_router
from .web_routes import router as web_router
from .doctors_routes import router as doctors_router
from .doctors_web_routes import router as doctors_web_router
from .application_routes import router as applications_router
from .application_to_donor_routes import router as application_to_donor_router
from .places import router as places_router
from .telegram_routes import router as telegram_router
from data import db_session

# Инициализация шаблонов для обработки ошибок
templates = Jinja2Templates(directory="templates")


def init_db(db_path: str = None) -> None:
    """Инициализация базы данных"""
    if db_path is None:
        # Читаем путь из переменной окружения или используем значение по умолчанию
        db_path = os.getenv("DATABASE_PATH", "database.sqlite")
    db_session.global_init(db_path)


@asynccontextmanager
async def lifespan(app_instance: FastAPI):
    """Lifecycle events для приложения"""
    # Startup
    init_db()
    yield
    # Shutdown (если нужно что-то закрыть)


app = FastAPI(
    title="SMS-Спаситель",
    description="Цифровая платформа для управления донорами крови",
    version="0.1.0",
    lifespan=lifespan
)

# Подключение статических файлов
app.mount("/static", StaticFiles(directory="static"), name="static")

# Подключение роутеров
# Важно: doctors_web_router должен быть подключен ПЕРЕД web_router,
# чтобы роуты /doctors/* обрабатывались первыми
app.include_router(donors_router, prefix="/donors", tags=["donors"])
app.include_router(doctors_web_router, tags=["doctors-web"])
app.include_router(web_router, tags=["web"])
app.include_router(doctors_router, prefix="/doctors", tags=["doctors"])
app.include_router(applications_router, prefix="/applications", tags=["applications"])
app.include_router(application_to_donor_router, prefix="/applications-to-donors", tags=["applications-to-donors"])
app.include_router(places_router, prefix="/places", tags=["places"])
app.include_router(telegram_router, prefix="/telegram", tags=["telegram"])


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """
    Глобальный обработчик HTTP исключений.
    Различает веб-запросы (HTML) и API-запросы (JSON).
    """
    # Специальная обработка для 401 Unauthorized
    if exc.status_code == 401:
        return await unauthorized_handler(request, exc)
    
    # Проверяем Accept заголовок для определения типа запроса
    accept = request.headers.get("accept", "")
    url_path = request.url.path
    
    # Определяем API префиксы
    api_prefixes = ["/donors", "/doctors", "/applications", "/applications-to-donors", "/places", "/telegram"]
    is_api_path = any(url_path.startswith(prefix) for prefix in api_prefixes)
    
    # Если это явно API путь и запрос JSON, возвращаем JSON
    if is_api_path and "application/json" in accept:
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail}
        )
    
    # Определяем, является ли запрос веб-запросом
    # Веб-запросы: не API путь ИЛИ имеют text/html в Accept ИЛИ не имеют явного Accept
    is_web_request = (
        not is_api_path or  # Если не API путь, то точно веб-запрос
        "text/html" in accept or
        (accept == "" and not is_api_path) or
        "*/*" in accept
    )
    
    # Для веб-запросов возвращаем HTML страницу с ошибкой
    if is_web_request:
        # Определяем понятное сообщение об ошибке
        error_messages = {
            403: "Доступ запрещен. Возможно, истек срок действия страницы или произошла ошибка безопасности.",
            404: "Страница не найдена.",
            500: "Внутренняя ошибка сервера.",
        }
        error_message = error_messages.get(exc.status_code, exc.detail)
        
        return templates.TemplateResponse(
            "error.html",
            {
                "request": request,
                "error_code": exc.status_code,
                "error_message": error_message,
                "error_detail": exc.detail,
                "active_page": None,
                "current_user": None
            },
            status_code=exc.status_code
        )
    
    # По умолчанию возвращаем JSON
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )


async def unauthorized_handler(request: Request, exc: HTTPException):
    """
    Обработчик для 401 Unauthorized исключений.
    Всегда выводит detail, если он передан.
    """
    accept = request.headers.get("accept", "")
    url_path = request.url.path
    
    # Определяем API префиксы
    api_prefixes = ["/donors", "/doctors", "/applications", "/applications-to-donors", "/places", "/telegram"]
    is_api_path = any(url_path.startswith(prefix) for prefix in api_prefixes)
    
    # Для API-запросов (JSON) возвращаем JSON с detail
    if is_api_path and "application/json" in accept:
        return JSONResponse(
            status_code=401,
            content={"detail": exc.detail if exc.detail else "Требуется авторизация"}
        )
    
    # Для веб-запросов (HTML) возвращаем HTML страницу с ошибкой
    # Используем detail, если он передан, иначе стандартное сообщение
    error_detail = exc.detail if exc.detail else "Требуется авторизация"
    error_message = error_detail  # Для 401 используем detail как основное сообщение
    
    return templates.TemplateResponse(
        "error.html",
        {
            "request": request,
            "error_code": 401,
            "error_message": error_message,
            "error_detail": error_detail,
            "active_page": None,
            "current_user": None
        },
        status_code=401
    )

