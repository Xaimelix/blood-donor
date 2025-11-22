import logging
import time
from flask import Flask, request, g

from api import app as api_app
from data import db_session
from logging_config import setup_logging, get_logger

DB_PATH = "donors.sqlite"

# Инициализация логирования
setup_logging()
logger = get_logger(__name__)


class LoggingMiddleware:
    """Middleware для логирования HTTP запросов и ответов."""
    
    def __init__(self, app):
        self.app = app
        app.before_request(self.before_request)
        app.after_request(self.after_request)
        app.teardown_request(self.teardown_request)
    
    def before_request(self):
        g.start_time = time.time()
        client_ip = request.environ.get('REMOTE_ADDR', 'unknown')
        logger.info(
            f"Входящий запрос: {request.method} {request.path} "
            f"от {client_ip}"
        )
    
    def after_request(self, response):
        process_time = time.time() - g.start_time
        logger.info(
            f"Ответ: {request.method} {request.path} - "
            f"Статус: {response.status_code} - "
            f"Время обработки: {process_time:.3f}с"
        )
        return response
    
    def teardown_request(self, exception):
        if exception:
            process_time = time.time() - g.start_time
            logger.error(
                f"Ошибка при обработке запроса {request.method} {request.path}: {str(exception)}",
                exc_info=True
            )


def create_application() -> Flask:
    application = api_app
    
    # Инициализация базы данных
    logger.info("Запуск приложения...")
    try:
        db_session.global_init(DB_PATH)
        logger.info(f"База данных инициализирована: {DB_PATH}")
    except Exception as e:
        logger.error(f"Ошибка при инициализации базы данных: {str(e)}", exc_info=True)
        raise
    
    logger.info("Приложение успешно запущено")
    
    # Добавляем middleware для логирования
    LoggingMiddleware(application)
    
    return application


app = create_application()

if __name__ == "__main__":
    app.run()