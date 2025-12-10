from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from .donors_routes import router as donors_router
from .web_routes import router as web_router
from .doctors_routes import router as doctors_router
from .application_routes import router as applications_router
from .application_to_donor_routes import router as application_to_donor_router
from .places import router as places_router
from .telegram_routes import router as telegram_router
from data import db_session


def init_db(db_path: str = "database.sqlite") -> None:
    """Инициализация базы данных"""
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
# Важно: web_router должен быть подключен ПЕРЕД doctors_router,
# чтобы веб-роуты /doctors/register, /doctors/login обрабатывались корректно
app.include_router(donors_router, prefix="/donors", tags=["donors"])
app.include_router(web_router, tags=["web"])
app.include_router(doctors_router, prefix="/doctors", tags=["doctors"])
app.include_router(applications_router, prefix="/applications", tags=["applications"])
app.include_router(application_to_donor_router, prefix="/applications-to-donors", tags=["applications-to-donors"])
app.include_router(places_router, prefix="/places", tags=["places"])
app.include_router(telegram_router, prefix="/telegram", tags=["telegram"])

