"""
Admin Panel analytics service (Phase 20).

All queries here are read-only aggregates over existing tables -- no new
write paths -- and are only reachable via get_current_admin_user (Phase 15
role-based access control).
"""

import logging
from datetime import datetime, timedelta, timezone
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.resume import Resume
from app.models.roadmap import Roadmap
from app.models.interview_session import InterviewSession
from app.models.chat_message import ChatMessage
from app.schemas.admin_schemas import AdminStatsResponse, RolePopularityEntry

logger = logging.getLogger(__name__)


def get_admin_stats(db: Session) -> AdminStatsResponse:
    seven_days_ago = datetime.now(timezone.utc) - timedelta(days=7)

    total_users = db.query(func.count(User.id)).scalar() or 0
    active_users = db.query(func.count(User.id)).filter(User.is_active.is_(True)).scalar() or 0
    total_resumes = db.query(func.count(Resume.id)).scalar() or 0
    total_roadmaps = db.query(func.count(Roadmap.id)).scalar() or 0
    total_interview_sessions = db.query(func.count(InterviewSession.id)).scalar() or 0
    total_chat_messages = db.query(func.count(ChatMessage.id)).scalar() or 0

    resumes_last_7_days = (
        db.query(func.count(Resume.id)).filter(Resume.created_at >= seven_days_ago).scalar() or 0
    )
    new_users_last_7_days = (
        db.query(func.count(User.id)).filter(User.created_at >= seven_days_ago).scalar() or 0
    )

    # Popular target roles: combine signal from both Roadmap.target_role and
    # Resume.target_role, since either could've been set depending on which
    # flow the user took.
    roadmap_role_counts = (
        db.query(Roadmap.target_role, func.count(Roadmap.id))
        .group_by(Roadmap.target_role)
        .all()
    )
    resume_role_counts = (
        db.query(Resume.target_role, func.count(Resume.id))
        .filter(Resume.target_role.isnot(None))
        .group_by(Resume.target_role)
        .all()
    )

    combined_counts = {}
    for role, count in list(roadmap_role_counts) + list(resume_role_counts):
        if not role:
            continue
        combined_counts[role] = combined_counts.get(role, 0) + count

    popular_roles = sorted(
        (RolePopularityEntry(target_role=role, count=count) for role, count in combined_counts.items()),
        key=lambda r: r.count,
        reverse=True,
    )[:10]

    # Average resume score across all resumes that have been scored
    scored_resumes = db.query(Resume.resume_score).filter(Resume.resume_score.isnot(None)).all()
    overall_scores = [
        row[0].get("overall_score") for row in scored_resumes
        if isinstance(row[0], dict) and row[0].get("overall_score") is not None
    ]
    average_resume_score = round(sum(overall_scores) / len(overall_scores), 1) if overall_scores else 0.0

    return AdminStatsResponse(
        total_users=total_users,
        active_users=active_users,
        total_resumes=total_resumes,
        total_roadmaps=total_roadmaps,
        total_interview_sessions=total_interview_sessions,
        total_chat_messages=total_chat_messages,
        resumes_uploaded_last_7_days=resumes_last_7_days,
        new_users_last_7_days=new_users_last_7_days,
        popular_target_roles=popular_roles,
        average_resume_score=average_resume_score,
    )


def list_all_users(db: Session, skip: int = 0, limit: int = 50):
    return db.query(User).order_by(User.created_at.desc()).offset(skip).limit(limit).all()


def set_user_active_status(db: Session, user_id: int, is_active: bool) -> User:
    from app.services.auth_service import get_user_by_id
    from app.utils.exceptions import AppException

    user = get_user_by_id(db, user_id)
    if not user:
        raise AppException(f"User with id {user_id} not found.", status_code=404)

    user.is_active = is_active
    db.commit()
    db.refresh(user)
    return user
