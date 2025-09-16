from sqlalchemy.orm import Session
from .config import settings
from ..db.session import SessionLocal


def get_db() -> Session:
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

