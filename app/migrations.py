from .database import engine, Base

def migrate():
    # Only create tables if not exist
    Base.metadata.create_all(bind=engine)
