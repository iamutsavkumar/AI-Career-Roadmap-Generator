"""
API routes for the Interview Question Generator (Phase 13).

Endpoint:
    POST /api/generate-interview-questions -> personalized question set,
         persisted as an InterviewSession for later retrieval.
"""

import logging
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.user import User
from app.models.interview_session import InterviewSession
from app.dependencies.auth_dependencies import get_current_user
from app.schemas.interview_schemas import InterviewQuestionRequest, InterviewQuestionResponse
from app.services.interview_question_service import generate_interview_questions

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["Interview Prep"])


@router.post(
    "/generate-interview-questions",
    response_model=InterviewQuestionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Generate personalized technical, behavioral, project, and HR interview questions",
)
async def generate_interview_questions_endpoint(
    payload: InterviewQuestionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Phase 13: Interview Question Generator.

    Produces technical/behavioral/project/HR question sets personalized to
    target_role, user_skills (skill gaps are weighted toward technical
    coverage), and resume_data (used to generate project-specific
    questions). The generated session is saved for the user.
    """
    result = generate_interview_questions(
        target_role=payload.target_role,
        user_skills=payload.user_skills,
        resume_data=payload.resume_data,
        difficulty=payload.difficulty,
    )

    session = InterviewSession(
        user_id=current_user.id,
        target_role=result.target_role,
        difficulty=payload.difficulty,
        technical_questions=[q.model_dump() for q in result.technical],
        behavioral_questions=[q.model_dump() for q in result.behavioral],
        project_questions=[q.model_dump() for q in result.project],
        hr_questions=[q.model_dump() for q in result.hr],
    )
    db.add(session)
    db.commit()

    return result
