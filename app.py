import time
import logging
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

from api import app
from logging_config import setup_logging, get_logger

# Инициализация логирования
setup_logging()
logger = get_logger(__name__)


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


# Добавляем middleware
app.add_middleware(LoggingMiddleware)


if __name__ == "__main__":
    import uvicorn
    logger.info("Запуск приложения...")
    uvicorn.run(app, host="127.0.0.1", port=5000, log_level="info")
