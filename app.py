import os
import time
import logging
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.sessions import SessionMiddleware
from fastapi import HTTPException, status
from urllib.parse import parse_qs
from api import app
from logging_config import setup_logging, get_logger
from api.dependencies import validate_csrf

# Инициализация логирования
setup_logging()
logger = get_logger(__name__)


def _get_session_secret() -> str:
    """Получить секрет для подписания сессий."""
    secret = os.getenv("SESSION_SECRET")
    if not secret:
        logger.warning("SESSION_SECRET не задан, используется небезопасное значение по умолчанию")
        secret = "dev-session-secret-change-me-please-32chars::((("
    return secret

# Для проде нужно установить SESSION_SECURE=true в config.env
use_https = os.getenv("SESSION_SECURE", "false").lower() == "true"


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware для логирования HTTP запросов и ответов."""
    
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        client_ip = request.client.host if request.client else "unknown"
        
        logger.info(
            f"Входящий запрос: {request.method} {request.url.path} "
            f"от {client_ip}"
        )
        
        try:
            response = await call_next(request)
            process_time = time.time() - start_time
            
            logger.info(
                f"Ответ: {request.method} {request.url.path} - "
                f"Статус: {response.status_code} - "
                f"Время обработки: {process_time:.3f}с"
            )
            
            return response
        except Exception as e:
            process_time = time.time() - start_time
            logger.error(
                f"Ошибка при обработке запроса {request.method} {request.url.path}: {str(e)}",
                exc_info=True
            )
            raise


class CSRFMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return await call_next(request)

        token = request.headers.get("X-CSRF-Token")
        body = None
        if not token:
            body = await request.body()
            request._body = body
            if request.headers.get("content-type", "").startswith("application/x-www-form-urlencoded"):
                form_data = parse_qs(body.decode())
                token = form_data.get("csrf_token", [None])[0]
            else:
                form = await request.form()
                request._form = form
                token = form.get("csrf_token")

        validate_csrf(request, token)
        return await call_next(request)


# сперва логирование (можно оставить)
app.add_middleware(LoggingMiddleware)

# затем CSRF (оно должно увидеть request.session)
app.add_middleware(CSRFMiddleware)

# последним добавляем SessionMiddleware, чтобы оно было outermost
app.add_middleware(
    SessionMiddleware,
    secret_key=_get_session_secret(),
    max_age=7 * 24 * 60 * 60,
    same_site="lax",
    https_only=use_https,
    session_cookie="session_id",
)


if __name__ == "__main__":
    import uvicorn
    logger.info("Запуск приложения...")
    uvicorn.run(app, host="127.0.0.1", port=5000, log_level="info")
