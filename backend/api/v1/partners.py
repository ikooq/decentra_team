from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from ...core.security import get_current_admin_user
from ...core.deps import get_db
from ...models.user import User
from ...models.partner import Partner
from ...schemas.partner import PartnerCreate, PartnerUpdate, PartnerOut

router = APIRouter()


@router.get("/", response_model=List[PartnerOut])
async def get_partners(
    tier: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Get partners (public)."""
    query = db.query(Partner)
    
    if tier:
        query = query.filter(Partner.tier == tier)
    
    partners = query.order_by(Partner.tier, Partner.name).all()
    return partners


@router.get("/{partner_id}", response_model=PartnerOut)
async def get_partner(partner_id: int, db: Session = Depends(get_db)):
    """Get partner by ID (public)."""
    partner = db.query(Partner).filter(Partner.id == partner_id).first()
    if not partner:
        raise HTTPException(status_code=404, detail="Partner not found")
    
    return partner


@router.post("/", response_model=PartnerOut)
async def create_partner(
    partner_data: PartnerCreate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Create a new partner (admin only)."""
    partner = Partner(**partner_data.dict())
    db.add(partner)
    db.commit()
    db.refresh(partner)
    
    return partner


@router.patch("/{partner_id}", response_model=PartnerOut)
async def update_partner(
    partner_id: int,
    partner_update: PartnerUpdate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Update partner (admin only)."""
    partner = db.query(Partner).filter(Partner.id == partner_id).first()
    if not partner:
        raise HTTPException(status_code=404, detail="Partner not found")
    
    # Update fields
    update_data = partner_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(partner, field, value)
    
    db.commit()
    db.refresh(partner)
    
    return partner


@router.delete("/{partner_id}")
async def delete_partner(
    partner_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Delete partner (admin only)."""
    partner = db.query(Partner).filter(Partner.id == partner_id).first()
    if not partner:
        raise HTTPException(status_code=404, detail="Partner not found")
    
    db.delete(partner)
    db.commit()
    
    return {"message": "Partner deleted successfully"}

