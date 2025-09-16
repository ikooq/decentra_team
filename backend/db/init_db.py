from sqlalchemy.orm import Session
from ..core.config import settings
from ..core.security import get_password_hash
from .session import SessionLocal
from ..models.user import User


def init_db() -> None:
    """Initialize database with admin user if not exists."""
    db = SessionLocal()
    try:
        # Check if admin user exists
        admin_user = db.query(User).filter(User.email == settings.email_admin).first()
        if not admin_user:
            admin_user = User(
                email=settings.email_admin,
                hashed_password=get_password_hash(settings.admin_pass),
                name="Admin",
                handle="admin",
                is_admin=True,
                is_active=True
            )
            db.add(admin_user)
            db.commit()
            print(f"Admin user created: {settings.email_admin}")
        else:
            print("Admin user already exists")
    finally:
        db.close()

