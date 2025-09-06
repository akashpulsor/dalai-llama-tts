from .database import engine, Base
from .models import Session
from sqlalchemy import inspect

def migrate():
    inspector = inspect(engine)
    if "sessions" not in inspector.get_table_names():
        print("[MIGRATION] Creating tables...")
        Base.metadata.create_all(bind=engine)
    else:
        print("[MIGRATION] Tables already exist, skipping migration.")
