from flask import Flask
from .database import db
from .routes import register_routes
import app.config as config

def create_app():
    app = Flask(__name__)

    # Load config and map DATABASE_URL to SQLALCHEMY_DATABASE_URI
    app.config.from_mapping(
        SQLALCHEMY_DATABASE_URI=config.DATABASE_URL,  # This line is changed
        DEFAULT_OPENAI_API_KEY=config.DEFAULT_OPENAI_API_KEY,
        TTS_DEFAULT_MODEL=config.TTS_DEFAULT_MODEL,
        STT_DEFAULT_MODEL=config.STT_DEFAULT_MODEL,
        SESSION_TIMEOUT_SECONDS=config.SESSION_TIMEOUT_SECONDS
    )

    db.init_app(app)
    register_routes(app)

    with app.app_context():
        db.create_all()  # create tables if not exist

    return app