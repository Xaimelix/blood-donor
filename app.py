from contextlib import asynccontextmanager

from fastapi import FastAPI

from api import app as api_app
from data import db_session

DB_PATH = "donors.sqlite"


def create_application() -> FastAPI:
    application = api_app

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        db_session.global_init(DB_PATH)
        yield

    application.router.lifespan_context = lifespan
    return application


app = create_application()
