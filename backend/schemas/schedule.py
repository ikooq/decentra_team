from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class EventBase(BaseModel):
    starts_at: datetime
    ends_at: datetime
    title: str
    location: Optional[str] = None
    track: Optional[str] = None
    description: Optional[str] = None


class EventCreate(EventBase):
    pass


class EventUpdate(EventBase):
    starts_at: Optional[datetime] = None
    ends_at: Optional[datetime] = None
    title: Optional[str] = None


class EventOut(EventBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

