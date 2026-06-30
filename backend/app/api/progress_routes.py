"""
API routes for Roadmap Progress Tracking (Phase 18).

Endpoints:
    POST  /api/roadmaps                       -> generate + save a roadmap for the user
    GET   /api/roadmaps                       -> list this user's saved roadmaps
    GET   /api/roadmaps/{roadmap_id}/progress -> full progress report
    PATCH /api/roadmaps/{roadmap_id}/progress -> update one skill's status
"""

import logging
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.user import User
from app.dependencies.auth_dependencies import get_current_user
from app.schemas.progress_schemas import (
    SaveRoadmapRequest,
    SkillProgressUpdateRequest,
    RoadmapOut,
    RoadmapProgressResponse,
)
from app.services.progress_service import (
    save_roadmap,
    list_roadmaps,
    update_skill_progress,
    get_roadmap_progress,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/roadmaps", tags=["Roadmap Progress"])


@router.post(
    "",
    response_model=RoadmapOut,
    status_code=status.HTTP_201_CREATED,
    summary="Generate and save a roadmap, seeding progress tracking",
)
async def create_roadmap(
    payload: SaveRoadmapRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return save_roadmap(
        db=db,
        user_id=current_user.id,
        target_role=payload.target_role,
        user_skills=payload.user_skills,
        hours_per_week=payload.hours_per_week,
    )


@router.get(
    "",
    response_model=list[RoadmapOut],
    summary="List the current user's saved roadmaps",
)
async def get_roadmaps(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_roadmaps(db, current_user.id)


@router.get(
    "/{roadmap_id}/progress",
    response_model=RoadmapProgressResponse,
    summary="Get the full progress report for a roadmap",
)
async def get_progress(
    roadmap_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_roadmap_progress(db, current_user.id, roadmap_id)


@router.patch(
    "/{roadmap_id}/progress",
    response_model=RoadmapProgressResponse,
    summary="Update a single skill's progress status (Not Started / In Progress / Completed)",
)
async def update_progress(
    roadmap_id: int,
    payload: SkillProgressUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    update_skill_progress(
        db=db,
        user_id=current_user.id,
        roadmap_id=roadmap_id,
        skill_name=payload.skill_name,
        status=payload.status,
    )
    return get_roadmap_progress(db, current_user.id, roadmap_id)
