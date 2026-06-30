"""
API routes for the AI Resume Scoring System (Phase 11).

Endpoint:
    POST /api/resumes/{resume_id}/score -> compute and cache an explainable score
"""

import logging
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.user import User
from app.dependencies.auth_dependencies import get_current_user
from app.schemas.resume_score_schemas import ResumeScoreRequest, ResumeScoreResponse
from app.services.resume_db_service import get_resume_by_id, update_resume_score
from app.services.resume_scoring_service import score_resume

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["Resume Scoring"])


@router.post(
    "/resumes/{resume_id}/score",
    response_model=ResumeScoreResponse,
    summary="Compute an explainable quality score for a parsed resume",
)
async def score_resume_endpoint(
    resume_id: int,
    payload: ResumeScoreRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Phase 11: AI Resume Scoring System.

    Scores the resume across Skills, Projects, Education, Certifications,
    Completeness, and Quality, with a weighted overall_score and a
    human-readable explanation per dimension. The result is cached on the
    resume record for quick retrieval later.
    """
    resume = get_resume_by_id(db, resume_id, user_id=current_user.id)
    result = score_resume(resume, target_role=payload.target_role)

    # Cache the score on the resume row for fast retrieval (e.g. dashboard)
    update_resume_score(db, resume_id, result.model_dump(), user_id=current_user.id)

    return result
