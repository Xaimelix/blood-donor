from flask import Flask

from .routes import router
from .users import router as users_router
from .web_routes import router as web_router

app = Flask(
    __name__,
    static_folder="../static",
    static_url_path="/static",
    template_folder="../templates"
)

app.config["JSON_AS_ASCII"] = False

# API роуты
app.register_blueprint(router)
app.register_blueprint(users_router)

# Веб-роуты
app.register_blueprint(web_router)


