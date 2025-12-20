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
    """Middleware для защиты от CSRF атак."""
    
    async def dispatch(self, request: Request, call_next):
        # Пропускаем безопасные методы
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"
        url_path = request.url.path
        content_type = request.headers.get("content-type", "")
        
        # Пропускаем API-запросы (JSON запросы не требуют CSRF защиты)
        # API-запросы обычно имеют Content-Type: application/json
        if "application/json" in content_type:
            logger.debug(
                f"CSRF защита: пропущен API-запрос {request.method} {url_path} "
                f"от {client_ip} (Content-Type: {content_type})"
            )
            return await call_next(request)
        
        # Пропускаем запросы к статическим файлам
        if url_path.startswith("/static/"):
            return await call_next(request)
        
        # Пытаемся получить токен из заголовка
        token = request.headers.get("X-CSRF-Token")
        token_source = "header"
        
        # Если токена нет в заголовке, ищем в теле запроса
        if not token:
            try:
                body = await request.body()
                request._body = body
                
                if content_type.startswith("application/x-www-form-urlencoded"):
                    form_data = parse_qs(body.decode())
                    token = form_data.get("csrf_token", [None])[0]
                    token_source = "form-urlencoded"
                elif "multipart/form-data" in content_type:
                    form = await request.form()
                    request._form = form
                    token = form.get("csrf_token")
                    token_source = "form-data"
                else:
                    # Для других типов контента токен не ожидается
                    token = None
                    token_source = "none"
            except Exception as e:
                logger.warning(
                    f"Ошибка при извлечении CSRF токена из тела запроса "
                    f"{request.method} {url_path} от {client_ip}: {str(e)}"
                )
                token = None
                token_source = "error"

        # Валидация CSRF токена
        try:
            validate_csrf(request, token)
        except HTTPException as e:
            # Логируем CSRF ошибку с деталями
            logger.warning(
                f"CSRF защита: неверный токен для {request.method} {url_path} "
                f"от {client_ip}. Источник токена: {token_source}, "
                f"Токен присутствует: {token is not None}"
            )
            raise
        except Exception as e:
            # Логируем неожиданные ошибки при валидации
            logger.error(
                f"Неожиданная ошибка при валидации CSRF токена "
                f"для {request.method} {url_path} от {client_ip}: {str(e)}",
                exc_info=True
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Ошибка при проверке безопасности запроса"
            )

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
    # Для Docker используем 0.0.0.0, для локальной разработки можно использовать 127.0.0.1
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "5000"))
    logger.info(f"Запуск приложения на {host}:{port}...")
    uvicorn.run(app, host=host, port=port, log_level="info")
