from flask import Flask

# from .api_routes import router
from .donors_routes import donors_router
from .web_routes import web_router
from data import db_session

app = Flask(
    __name__,
    static_folder="../static",
    static_url_path="/static",
    template_folder="../templates"
)

def init_db(db_path: str = "donors.sqlite") -> None:
    db_session.global_init(db_path)

app.config["JSON_AS_ASCII"] = False

# API роуты
app.register_blueprint(donors_router)

# Веб-роуты
app.register_blueprint(web_router)


