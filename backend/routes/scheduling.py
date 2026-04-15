"""
Post scheduling route.
Allows users to create, list, and manage scheduled posts.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime
from ..database import get_db
from ..models import ScheduledPost

router = APIRouter()


class SchedulePostRequest(BaseModel):
    content: str
    platform: str
    scheduled_time: str  # ISO format: "2025-03-15T14:30:00"
    agency_id: int = None


@router.post("/schedule-post")
def create_scheduled_post(req: SchedulePostRequest, db: Session = Depends(get_db)):
    """Schedule a new post for future publishing."""
    try:
        scheduled_dt = datetime.fromisoformat(req.scheduled_time)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use ISO format: 2025-03-15T14:30:00")

    if scheduled_dt <= datetime.utcnow():
        raise HTTPException(status_code=400, detail="Scheduled time must be in the future")

    post = ScheduledPost(
        content=req.content,
        platform=req.platform,
        scheduled_time=scheduled_dt,
        agency_id=req.agency_id,
        status="scheduled",
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return {"message": "Post scheduled successfully", "post_id": post.id, "scheduled_time": str(scheduled_dt)}


@router.get("/scheduled-posts")
def list_scheduled_posts(status: str = None, db: Session = Depends(get_db)):
    """List all scheduled posts, optionally filtered by status."""
    query = db.query(ScheduledPost).order_by(ScheduledPost.scheduled_time)
    if status:
        query = query.filter(ScheduledPost.status == status)
    posts = query.all()
    return [
        {
            "id": p.id,
            "content": p.content,
            "platform": p.platform,
            "scheduled_time": str(p.scheduled_time),
            "status": p.status,
            "posted": p.posted,
        }
        for p in posts
    ]


@router.delete("/scheduled-posts/{post_id}")
def cancel_scheduled_post(post_id: int, db: Session = Depends(get_db)):
    """Cancel a scheduled post."""
    post = db.query(ScheduledPost).filter(ScheduledPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Scheduled post not found")
    if post.posted:
        raise HTTPException(status_code=400, detail="Cannot cancel an already posted post")

    post.status = "cancelled"
    db.commit()
    return {"message": "Scheduled post cancelled", "post_id": post_id}
