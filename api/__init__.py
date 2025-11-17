from fastapi import FastAPI

from .routes import router

app = FastAPI(
    title="Blood Donor Notification API",
    version="0.1.0",
    description="REST API для управления донорами и отправки SMS-уведомлений."
)

app.include_router(router)


