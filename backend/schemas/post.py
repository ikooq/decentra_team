from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class PostBase(BaseModel):
    title: str
    slug: str
    excerpt: Optional[str] = None
    content_md: Optional[str] = None
    cover_image: Optional[str] = None


class PostCreate(PostBase):
    pass


class PostUpdate(PostBase):
    title: Optional[str] = None
    slug: Optional[str] = None


class PostOut(PostBase):
    id: int
    published_at: Optional[datetime] = None
    is_published: bool
    created_at: datetime

    class Config:
        from_attributes = True

