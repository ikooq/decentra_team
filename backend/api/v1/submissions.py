from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional

from ...core.security import get_current_active_user
from ...core.deps import get_db
from ...models.user import User
from ...models.team import Team
from ...models.team_member import TeamMember
from ...models.submission import Submission, SubmissionStatus
from ...schemas.submission import SubmissionCreate, SubmissionUpdate, SubmissionOut, SubmissionStatusUpdate
from ...services.file_service import file_service
from ...services.email_service import email_service

router = APIRouter()


def get_user_team(db: Session, user_id: int) -> Optional[Team]:
    """Get user's team."""
    membership = db.query(TeamMember).filter(TeamMember.user_id == user_id).first()
    if not membership:
        return None
    return db.query(Team).filter(Team.id == membership.team_id).first()


@router.post("/", response_model=SubmissionOut)
async def create_submission(
    title: str = Form(...),
    summary: Optional[str] = Form(None),
    repo_url: Optional[str] = Form(None),
    demo_url: Optional[str] = Form(None),
    video_url: Optional[str] = Form(None),
    pdf_file: Optional[UploadFile] = File(None),
    poster_file: Optional[UploadFile] = File(None),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new submission."""
    # Check if user is in a team
    team = get_user_team(db, current_user.id)
    if not team:
        raise HTTPException(
            status_code=400,
            detail="You must be a member of a team to submit"
        )
    
    # Check if team already has a submission
    existing_submission = db.query(Submission).filter(Submission.team_id == team.id).first()
    if existing_submission:
        raise HTTPException(
            status_code=400,
            detail="Your team already has a submission"
        )
    
    # Handle file uploads
    pdf_path = None
    poster_path = None
    
    if pdf_file:
        pdf_path = await file_service.save_pdf(pdf_file)
    
    if poster_file:
        poster_path = await file_service.save_image(poster_file)
    
    # Create submission
    submission = Submission(
        team_id=team.id,
        title=title,
        summary=summary,
        repo_url=repo_url,
        demo_url=demo_url,
        video_url=video_url,
        pdf_path=pdf_path,
        poster_path=poster_path,
        status=SubmissionStatus.DRAFT
    )
    
    db.add(submission)
    db.commit()
    db.refresh(submission)
    
    return submission


@router.get("/", response_model=List[SubmissionOut])
async def get_my_submissions(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get current user's team submissions."""
    team = get_user_team(db, current_user.id)
    if not team:
        return []
    
    submissions = db.query(Submission).filter(Submission.team_id == team.id).all()
    return submissions


@router.get("/{submission_id}", response_model=SubmissionOut)
async def get_submission(
    submission_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get submission by ID."""
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")
    
    # Check if user is member of the team that owns this submission
    team = get_user_team(db, current_user.id)
    if not team or team.id != submission.team_id:
        raise HTTPException(
            status_code=403,
            detail="You can only view your team's submissions"
        )
    
    return submission


@router.patch("/{submission_id}", response_model=SubmissionOut)
async def update_submission(
    submission_id: int,
    title: Optional[str] = Form(None),
    summary: Optional[str] = Form(None),
    repo_url: Optional[str] = Form(None),
    demo_url: Optional[str] = Form(None),
    video_url: Optional[str] = Form(None),
    pdf_file: Optional[UploadFile] = File(None),
    poster_file: Optional[UploadFile] = File(None),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update submission."""
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")
    
    # Check if user is member of the team that owns this submission
    team = get_user_team(db, current_user.id)
    if not team or team.id != submission.team_id:
        raise HTTPException(
            status_code=403,
            detail="You can only update your team's submissions"
        )
    
    # Update fields
    if title is not None:
        submission.title = title
    if summary is not None:
        submission.summary = summary
    if repo_url is not None:
        submission.repo_url = repo_url
    if demo_url is not None:
        submission.demo_url = demo_url
    if video_url is not None:
        submission.video_url = video_url
    
    # Handle file uploads
    if pdf_file:
        # Delete old PDF if exists
        if submission.pdf_path:
            file_service.delete_file(submission.pdf_path)
        submission.pdf_path = await file_service.save_pdf(pdf_file)
    
    if poster_file:
        # Delete old poster if exists
        if submission.poster_path:
            file_service.delete_file(submission.poster_path)
        submission.poster_path = await file_service.save_image(poster_file)
    
    db.commit()
    db.refresh(submission)
    
    return submission


@router.post("/{submission_id}/submit")
async def submit_submission(
    submission_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Submit submission for review."""
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")
    
    # Check if user is member of the team that owns this submission
    team = get_user_team(db, current_user.id)
    if not team or team.id != submission.team_id:
        raise HTTPException(
            status_code=403,
            detail="You can only submit your team's submissions"
        )
    
    # Update status
    submission.status = SubmissionStatus.SUBMITTED
    db.commit()
    
    # Send confirmation email to team members
    team_members = db.query(TeamMember).filter(TeamMember.team_id == team.id).all()
    for member in team_members:
        user = db.query(User).filter(User.id == member.user_id).first()
        if user:
            await email_service.send_submission_confirmation(user.email, submission.title)
    
    return {"message": "Submission submitted successfully"}


@router.delete("/{submission_id}")
async def delete_submission(
    submission_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete submission."""
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")
    
    # Check if user is member of the team that owns this submission
    team = get_user_team(db, current_user.id)
    if not team or team.id != submission.team_id:
        raise HTTPException(
            status_code=403,
            detail="You can only delete your team's submissions"
        )
    
    # Delete files
    if submission.pdf_path:
        file_service.delete_file(submission.pdf_path)
    if submission.poster_path:
        file_service.delete_file(submission.poster_path)
    
    db.delete(submission)
    db.commit()
    
    return {"message": "Submission deleted successfully"}

