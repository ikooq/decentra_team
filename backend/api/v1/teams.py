from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import secrets
import string

from ...core.security import get_current_active_user
from ...core.deps import get_db
from ...models.user import User
from ...models.team import Team
from ...models.team_member import TeamMember
from ...schemas.team import TeamCreate, TeamUpdate, TeamOut, TeamJoin, TeamMemberOut

router = APIRouter()


def generate_invite_code() -> str:
    """Generate a random invite code."""
    return ''.join(secrets.choices(string.ascii_uppercase + string.digits, k=8))


@router.post("/", response_model=TeamOut)
async def create_team(
    team_data: TeamCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new team."""
    # Check if user is already in a team
    existing_membership = db.query(TeamMember).filter(
        TeamMember.user_id == current_user.id
    ).first()
    
    if existing_membership:
        raise HTTPException(
            status_code=400,
            detail="You are already a member of a team"
        )
    
    # Create team
    invite_code = generate_invite_code()
    team = Team(
        name=team_data.name,
        track=team_data.track,
        description=team_data.description,
        invite_code=invite_code,
        owner_id=current_user.id
    )
    
    db.add(team)
    db.commit()
    db.refresh(team)
    
    # Add owner as team member
    team_member = TeamMember(
        user_id=current_user.id,
        team_id=team.id,
        role="owner"
    )
    db.add(team_member)
    db.commit()
    
    return team


@router.get("/{team_id}", response_model=TeamOut)
async def get_team(
    team_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get team by ID."""
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    
    return team


@router.get("/", response_model=List[TeamOut])
async def get_teams(
    track: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Get teams with optional filtering."""
    query = db.query(Team)
    
    if track:
        query = query.filter(Team.track == track)
    
    if search:
        query = query.filter(Team.name.contains(search))
    
    teams = query.all()
    return teams


@router.post("/{team_id}/join", response_model=TeamMemberOut)
async def join_team(
    team_id: int,
    join_data: TeamJoin,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Join a team using invite code."""
    # Check if user is already in a team
    existing_membership = db.query(TeamMember).filter(
        TeamMember.user_id == current_user.id
    ).first()
    
    if existing_membership:
        raise HTTPException(
            status_code=400,
            detail="You are already a member of a team"
        )
    
    # Find team by invite code
    team = db.query(Team).filter(
        Team.id == team_id,
        Team.invite_code == join_data.invite_code
    ).first()
    
    if not team:
        raise HTTPException(
            status_code=400,
            detail="Invalid team ID or invite code"
        )
    
    # Add user to team
    team_member = TeamMember(
        user_id=current_user.id,
        team_id=team.id,
        role="member"
    )
    
    db.add(team_member)
    db.commit()
    db.refresh(team_member)
    
    return team_member


@router.delete("/{team_id}/leave")
async def leave_team(
    team_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Leave a team."""
    # Find team membership
    membership = db.query(TeamMember).filter(
        TeamMember.user_id == current_user.id,
        TeamMember.team_id == team_id
    ).first()
    
    if not membership:
        raise HTTPException(
            status_code=404,
            detail="You are not a member of this team"
        )
    
    # Check if user is the owner
    if membership.role == "owner":
        raise HTTPException(
            status_code=400,
            detail="Team owner cannot leave the team. Transfer ownership first."
        )
    
    db.delete(membership)
    db.commit()
    
    return {"message": "Successfully left the team"}


@router.patch("/{team_id}", response_model=TeamOut)
async def update_team(
    team_id: int,
    team_update: TeamUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update team (owner only)."""
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    
    # Check if user is the owner
    if team.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Only team owner can update the team"
        )
    
    # Update team fields
    update_data = team_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(team, field, value)
    
    db.commit()
    db.refresh(team)
    
    return team

