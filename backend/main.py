from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import os

from .core.config import settings
from .db.session import engine, SessionLocal
from .db.init_db import init_db
from .models import user, team, team_member, submission, post, schedule, partner
from .api.v1 import auth, users, teams, submissions, posts, schedule, partners, admin
from .fixtures import create_fixtures

# Create database tables
user.Base.metadata.create_all(bind=engine)

# Initialize database with admin user
init_db()

# Create fixtures for development
if settings.database_url.startswith("sqlite"):
    db = SessionLocal()
    try:
        create_fixtures(db)
    finally:
        db.close()

def create_app() -> FastAPI:
    app = FastAPI(
        title="Decentrathon 4.0 API",
        description="API for Decentrathon 4.0 hackathon platform",
        version="1.0.0"
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Mount static files
    if os.path.exists(settings.upload_dir):
        app.mount("/static", StaticFiles(directory=settings.upload_dir), name="static")

    # Include routers
    app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
    app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
    app.include_router(teams.router, prefix="/api/v1/teams", tags=["teams"])
    app.include_router(submissions.router, prefix="/api/v1/submissions", tags=["submissions"])
    app.include_router(posts.router, prefix="/api/v1/posts", tags=["posts"])
    app.include_router(schedule.router, prefix="/api/v1/schedule", tags=["schedule"])
    app.include_router(partners.router, prefix="/api/v1/partners", tags=["partners"])
    app.include_router(admin.router, prefix="/api/v1/admin", tags=["admin"])

    @app.get("/")
    async def root():
        return {"message": "Decentrathon 4.0 API", "version": "1.0.0"}

    @app.get("/health")
    async def health_check():
        return {"status": "healthy"}

    return app

app = create_app()
