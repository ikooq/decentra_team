from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class TeamBase(BaseModel):
    name: str
    track: Optional[str] = None
    description: Optional[str] = None


class TeamCreate(TeamBase):
    pass


class TeamUpdate(TeamBase):
    name: Optional[str] = None


class TeamOut(TeamBase):
    id: int
    invite_code: str
    owner_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class TeamJoin(BaseModel):
    invite_code: str


class TeamMemberOut(BaseModel):
    id: int
    user_id: int
    team_id: int
    role: str
    joined_at: datetime

    class Config:
        from_attributes = True

