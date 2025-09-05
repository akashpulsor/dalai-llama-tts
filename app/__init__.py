from flask import Flask
from .database import db
from .routes import register_routes

def create_app():
    app = Flask(__name__)
    app.config.from_object("app.config.Config")

    db.init_app(app)
    register_routes(app)

    with app.app_context():
        db.create_all()  # <-- This will create tables if they don’t exist

    return app
