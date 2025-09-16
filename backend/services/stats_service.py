from sqlalchemy.orm import Session
from sqlalchemy import func
from ..models.user import User
from ..models.team import Team
from ..models.submission import Submission, SubmissionStatus


class StatsService:
    def __init__(self, db: Session):
        self.db = db

    def get_user_stats(self) -> dict:
        """Get user statistics."""
        total_users = self.db.query(User).count()
        active_users = self.db.query(User).filter(User.is_active == True).count()
        admin_users = self.db.query(User).filter(User.is_admin == True).count()
        
        return {
            "total_users": total_users,
            "active_users": active_users,
            "admin_users": admin_users
        }

    def get_team_stats(self) -> dict:
        """Get team statistics."""
        total_teams = self.db.query(Team).count()
        
        # Teams by track
        teams_by_track = self.db.query(
            Team.track, 
            func.count(Team.id)
        ).group_by(Team.track).all()
        
        return {
            "total_teams": total_teams,
            "teams_by_track": dict(teams_by_track) if teams_by_track else {}
        }

    def get_submission_stats(self) -> dict:
        """Get submission statistics."""
        total_submissions = self.db.query(Submission).count()
        
        # Submissions by status
        submissions_by_status = self.db.query(
            Submission.status,
            func.count(Submission.id)
        ).group_by(Submission.status).all()
        
        return {
            "total_submissions": total_submissions,
            "submissions_by_status": dict(submissions_by_status) if submissions_by_status else {}
        }

    def get_overall_stats(self) -> dict:
        """Get overall statistics."""
        user_stats = self.get_user_stats()
        team_stats = self.get_team_stats()
        submission_stats = self.get_submission_stats()
        
        return {
            "users": user_stats,
            "teams": team_stats,
            "submissions": submission_stats
        }

