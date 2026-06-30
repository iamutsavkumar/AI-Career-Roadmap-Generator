"""
API routes for Resume vs Job Description Matching (Phase 12).

Endpoint:
    POST /api/match-job-description -> compare resume_data against a pasted JD
"""

import logging
from fastapi import APIRouter, Depends

from app.models.user import User
from app.dependencies.auth_dependencies import get_current_user
from app.schemas.job_match_schemas import JobMatchRequest, JobMatchResponse
from app.services.job_match_service import match_resume_to_job

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["Job Matching"])


@router.post(
    "/match-job-description",
    response_model=JobMatchResponse,
    summary="Compare structured resume data against a pasted job description",
)
async def match_job_description(
    payload: JobMatchRequest,
    current_user: User = Depends(get_current_user),
):
    """
    Phase 12: Resume vs Job Description Matching.

    Computes match_percentage, matched_keywords, missing_keywords, and
    actionable suggestions using TF-IDF cosine similarity plus skills
    taxonomy keyword extraction (and an optional semantic similarity score
    if sentence-transformers is available).
    """
    return match_resume_to_job(payload.resume_data, payload.job_description)
