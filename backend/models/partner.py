from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from ..db.session import Base


class Partner(Base):
    __tablename__ = "partners"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    logo_url = Column(String, nullable=True)
    website = Column(String, nullable=True)
    tier = Column(String, default="bronze")  # bronze, silver, gold, platinum
    created_at = Column(DateTime(timezone=True), server_default=func.now())

