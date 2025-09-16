from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from ...core.security import get_current_admin_user
from ...core.deps import get_db
from ...models.user import User
from ...models.post import Post
from ...schemas.post import PostCreate, PostUpdate, PostOut

router = APIRouter()


@router.get("/", response_model=List[PostOut])
async def get_posts(
    published_only: bool = Query(True),
    limit: int = Query(10, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Get posts (public)."""
    query = db.query(Post)
    
    if published_only:
        query = query.filter(Post.is_published == True)
    
    posts = query.offset(offset).limit(limit).all()
    return posts


@router.get("/{slug}", response_model=PostOut)
async def get_post(slug: str, db: Session = Depends(get_db)):
    """Get post by slug (public)."""
    post = db.query(Post).filter(
        Post.slug == slug,
        Post.is_published == True
    ).first()
    
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    return post


@router.post("/", response_model=PostOut)
async def create_post(
    post_data: PostCreate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Create a new post (admin only)."""
    # Check if slug already exists
    existing_post = db.query(Post).filter(Post.slug == post_data.slug).first()
    if existing_post:
        raise HTTPException(
            status_code=400,
            detail="Post with this slug already exists"
        )
    
    post = Post(**post_data.dict())
    db.add(post)
    db.commit()
    db.refresh(post)
    
    return post


@router.patch("/{post_id}", response_model=PostOut)
async def update_post(
    post_id: int,
    post_update: PostUpdate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Update post (admin only)."""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # Check if new slug already exists
    if post_update.slug and post_update.slug != post.slug:
        existing_post = db.query(Post).filter(
            Post.slug == post_update.slug,
            Post.id != post_id
        ).first()
        if existing_post:
            raise HTTPException(
                status_code=400,
                detail="Post with this slug already exists"
            )
    
    # Update fields
    update_data = post_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(post, field, value)
    
    db.commit()
    db.refresh(post)
    
    return post


@router.delete("/{post_id}")
async def delete_post(
    post_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Delete post (admin only)."""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    db.delete(post)
    db.commit()
    
    return {"message": "Post deleted successfully"}


@router.post("/{post_id}/publish")
async def publish_post(
    post_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Publish post (admin only)."""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    post.is_published = True
    post.published_at = datetime.utcnow()
    db.commit()
    
    return {"message": "Post published successfully"}

