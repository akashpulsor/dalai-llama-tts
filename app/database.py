from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from .config import DATABASE_URL

# Flask-SQLAlchemy instance
db = SQLAlchemy()

# SQLAlchemy Core engine (for migrations / direct access)
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def init_db():
    import app.models
    Base.metadata.create_all(bind=engine)
    print("Database initialized")
