from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class PartnerBase(BaseModel):
    name: str
    logo_url: Optional[str] = None
    website: Optional[str] = None
    tier: str = "bronze"


class PartnerCreate(PartnerBase):
    pass


class PartnerUpdate(PartnerBase):
    name: Optional[str] = None
    tier: Optional[str] = None


class PartnerOut(PartnerBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

