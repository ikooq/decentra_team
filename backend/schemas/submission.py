from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from ..models.submission import SubmissionStatus


class SubmissionBase(BaseModel):
    title: str
    summary: Optional[str] = None
    repo_url: Optional[str] = None
    demo_url: Optional[str] = None
    video_url: Optional[str] = None


class SubmissionCreate(SubmissionBase):
    pass


class SubmissionUpdate(SubmissionBase):
    title: Optional[str] = None


class SubmissionOut(SubmissionBase):
    id: int
    team_id: int
    pdf_path: Optional[str] = None
    poster_path: Optional[str] = None
    status: SubmissionStatus
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class SubmissionStatusUpdate(BaseModel):
    status: SubmissionStatus

