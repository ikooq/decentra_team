from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from typing import List
import csv
import io

from ...core.security import get_current_admin_user
from ...core.deps import get_db
from ...models.user import User
from ...models.team import Team
from ...models.submission import Submission, SubmissionStatus
from ...models.team_member import TeamMember
from ...schemas.submission import SubmissionStatusUpdate
from ...services.stats_service import StatsService

router = APIRouter()


@router.get("/stats")
async def get_admin_stats(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Get admin statistics."""
    stats_service = StatsService(db)
    return stats_service.get_overall_stats()


@router.get("/submissions", response_model=List[dict])
async def get_all_submissions(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Get all submissions for admin review."""
    submissions = db.query(Submission).all()
    
    result = []
    for submission in submissions:
        team = db.query(Team).filter(Team.id == submission.team_id).first()
        result.append({
            "id": submission.id,
            "title": submission.title,
            "team_name": team.name if team else "Unknown",
            "status": submission.status,
            "created_at": submission.created_at,
            "updated_at": submission.updated_at
        })
    
    return result


@router.patch("/submissions/{submission_id}/status")
async def update_submission_status(
    submission_id: int,
    status_update: SubmissionStatusUpdate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Update submission status (admin only)."""
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")
    
    submission.status = status_update.status
    db.commit()
    
    return {"message": f"Submission status updated to {status_update.status}"}


@router.get("/export/users")
async def export_users_csv(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Export users to CSV."""
    users = db.query(User).all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow([
        "ID", "Email", "Name", "Handle", "City", "Skills", 
        "Is Active", "Is Admin", "Created At"
    ])
    
    # Write data
    for user in users:
        writer.writerow([
            user.id, user.email, user.name, user.handle, user.city, user.skills,
            user.is_active, user.is_admin, user.created_at
        ])
    
    output.seek(0)
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=users.csv"}
    )


@router.get("/export/teams")
async def export_teams_csv(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Export teams to CSV."""
    teams = db.query(Team).all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow([
        "ID", "Name", "Track", "Description", "Invite Code", 
        "Owner ID", "Created At"
    ])
    
    # Write data
    for team in teams:
        writer.writerow([
            team.id, team.name, team.track, team.description, team.invite_code,
            team.owner_id, team.created_at
        ])
    
    output.seek(0)
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=teams.csv"}
    )


@router.get("/export/submissions")
async def export_submissions_csv(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Export submissions to CSV."""
    submissions = db.query(Submission).all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow([
        "ID", "Team ID", "Title", "Summary", "Repo URL", "Demo URL", 
        "Video URL", "Status", "Created At", "Updated At"
    ])
    
    # Write data
    for submission in submissions:
        writer.writerow([
            submission.id, submission.team_id, submission.title, submission.summary,
            submission.repo_url, submission.demo_url, submission.video_url,
            submission.status, submission.created_at, submission.updated_at
        ])
    
    output.seek(0)
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=submissions.csv"}
    )

