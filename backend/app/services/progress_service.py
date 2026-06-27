"""
Roadmap Progress Tracking (Phase 18).

Persists generated roadmaps (Roadmap model) and lets users mark individual
skills as Not Started / In Progress / Completed (SkillProgress model),
computing completion analytics on demand.
"""

import logging
from typing import List, Optional
from sqlalchemy.orm import Session

from app.models.roadmap import Roadmap
from app.models.skill_progress import SkillProgress, ProgressStatus
from app.services.roadmap_service import generate_roadmap
from app.utils.skill_levels import get_skill_level
from app.utils.exceptions import AppException
from app.schemas.progress_schemas import RoadmapProgressResponse, RoadmapOut, SkillProgressOut

logger = logging.getLogger(__name__)


class RoadmapNotFoundError(AppException):
    def __init__(self, roadmap_id: int):
        super().__init__(f"Roadmap with id {roadmap_id} was not found.", status_code=404)


def save_roadmap(
    db: Session,
    user_id: int,
    target_role: str,
    user_skills: List[str],
    hours_per_week: Optional[float] = None,
) -> Roadmap:
    """
    Generate a roadmap (Phase 6) and persist it, also seeding a
    SkillProgress row (status=Not Started) for every missing skill so
    progress can be tracked immediately.
    """
    result = generate_roadmap(user_skills, target_role)

    roadmap = Roadmap(
        user_id=user_id,
        target_role=target_role,
        user_skills_snapshot=user_skills,
        beginner_skills=result.beginner.skills,
        intermediate_skills=result.intermediate.skills,
        advanced_skills=result.advanced.skills,
        total_estimated_weeks=result.total_estimated_weeks,
        hours_per_week=hours_per_week,
    )
    db.add(roadmap)
    db.commit()
    db.refresh(roadmap)

    all_skills = result.beginner.skills + result.intermediate.skills + result.advanced.skills
    for skill in all_skills:
        progress = SkillProgress(
            user_id=user_id,
            roadmap_id=roadmap.id,
            skill_name=skill,
            level=get_skill_level(skill),
            status=ProgressStatus.NOT_STARTED,
        )
        db.add(progress)
    db.commit()

    return roadmap


def get_roadmap_by_id(db: Session, roadmap_id: int, user_id: int) -> Roadmap:
    roadmap = (
        db.query(Roadmap)
        .filter(Roadmap.id == roadmap_id, Roadmap.user_id == user_id)
        .first()
    )
    if not roadmap:
        raise RoadmapNotFoundError(roadmap_id)
    return roadmap


def list_roadmaps(db: Session, user_id: int) -> List[Roadmap]:
    return db.query(Roadmap).filter(Roadmap.user_id == user_id).order_by(Roadmap.created_at.desc()).all()


def update_skill_progress(db: Session, user_id: int, roadmap_id: int, skill_name: str, status: str) -> SkillProgress:
    """Update (or create, defensively) the progress row for a given skill within a roadmap."""
    get_roadmap_by_id(db, roadmap_id, user_id)  # ownership check; raises if not found/owned

    progress = (
        db.query(SkillProgress)
        .filter(
            SkillProgress.roadmap_id == roadmap_id,
            SkillProgress.user_id == user_id,
            SkillProgress.skill_name == skill_name,
        )
        .first()
    )

    if not progress:
        # Defensive fallback: skill wasn't part of the original roadmap snapshot
        # (e.g. roadmap regenerated with different inputs); create it on the fly.
        progress = SkillProgress(
            user_id=user_id,
            roadmap_id=roadmap_id,
            skill_name=skill_name,
            level=get_skill_level(skill_name),
            status=ProgressStatus(status),
        )
        db.add(progress)
    else:
        progress.status = ProgressStatus(status)

    db.commit()
    db.refresh(progress)
    return progress


def get_roadmap_progress(db: Session, user_id: int, roadmap_id: int) -> RoadmapProgressResponse:
    """Compute the full progress report (completion %, counts) for a roadmap."""
    roadmap = get_roadmap_by_id(db, roadmap_id, user_id)

    progress_entries = (
        db.query(SkillProgress)
        .filter(SkillProgress.roadmap_id == roadmap_id, SkillProgress.user_id == user_id)
        .all()
    )

    total = len(progress_entries)
    completed = sum(1 for p in progress_entries if p.status == ProgressStatus.COMPLETED)
    in_progress = sum(1 for p in progress_entries if p.status == ProgressStatus.IN_PROGRESS)
    not_started = sum(1 for p in progress_entries if p.status == ProgressStatus.NOT_STARTED)

    completion_percentage = round((completed / total) * 100, 1) if total else 0.0

    return RoadmapProgressResponse(
        roadmap=RoadmapOut.model_validate(roadmap),
        progress=[SkillProgressOut.model_validate(p) for p in progress_entries],
        completion_percentage=completion_percentage,
        completed_count=completed,
        in_progress_count=in_progress,
        not_started_count=not_started,
        total_skills=total,
    )
