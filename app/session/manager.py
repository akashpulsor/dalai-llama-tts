import uuid, time
from sqlalchemy.orm import Session as DbSession
from ..models import Session, Message
from ..config import SESSION_TIMEOUT_SECONDS
from ..database import SessionLocal

def create_session(user_id: str):
    db: DbSession = SessionLocal()
    sess_id = str(uuid.uuid4())
    session = Session(id=sess_id, user_id=user_id)
    db.add(session)
    db.commit()
    db.close()
    return sess_id

def add_message(session_id: str, role: str, content: str):
    db: DbSession = SessionLocal()
    msg = Message(session_id=session_id, role=role, content=content)
    db.add(msg)
    db.commit()
    db.close()

def get_session_messages(session_id: str):
    db: DbSession = SessionLocal()
    msgs = db.query(Message).filter(Message.session_id==session_id).order_by(Message.created_at).all()
    db.close()
    return [{"role": m.role, "content": m.content} for m in msgs]

def end_session(session_id: str):
    db: DbSession = SessionLocal()
    session = db.query(Session).filter(Session.id==session_id).first()
    if session:
        db.delete(session)
        db.commit()
    db.close()
