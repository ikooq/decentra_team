from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from ...core.security import get_current_admin_user
from ...core.deps import get_db
from ...models.user import User
from ...models.schedule import Event
from ...schemas.schedule import EventCreate, EventUpdate, EventOut

router = APIRouter()


@router.get("/", response_model=List[EventOut])
async def get_events(
    track: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Get events (public)."""
    query = db.query(Event)
    
    if track:
        query = query.filter(Event.track == track)
    
    events = query.order_by(Event.starts_at).all()
    return events


@router.get("/{event_id}", response_model=EventOut)
async def get_event(event_id: int, db: Session = Depends(get_db)):
    """Get event by ID (public)."""
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    return event


@router.post("/", response_model=EventOut)
async def create_event(
    event_data: EventCreate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Create a new event (admin only)."""
    event = Event(**event_data.dict())
    db.add(event)
    db.commit()
    db.refresh(event)
    
    return event


@router.patch("/{event_id}", response_model=EventOut)
async def update_event(
    event_id: int,
    event_update: EventUpdate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Update event (admin only)."""
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Update fields
    update_data = event_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(event, field, value)
    
    db.commit()
    db.refresh(event)
    
    return event


@router.delete("/{event_id}")
async def delete_event(
    event_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Delete event (admin only)."""
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    db.delete(event)
    db.commit()
    
    return {"message": "Event deleted successfully"}

