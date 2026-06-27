"""
API routes for the Skill Gap Analysis Engine and Roadmap Generator (Part 2).

Endpoints:
    POST /api/skill-gap-analysis      -> Phase 5: compare user skills vs target role
    POST /api/generate-roadmap        -> Phase 6: leveled learning roadmap
    POST /api/recommend-projects      -> Phase 7: hands-on project recommendations
    POST /api/recommend-certifications -> Phase 8: ranked certification recommendations
    POST /api/predict-timeline        -> Phase 9: hours/week-based completion estimate
    GET  /api/career-roles            -> Phase 4: list available target roles
    GET  /api/career-roles/{role}     -> Phase 4: full requirements for one role
"""

import logging
from fastapi import APIRouter, status

from app.schemas.skill_gap_schemas import SkillGapRequest, SkillGapResponse
from app.schemas.roadmap_schemas import RoadmapRequest, RoadmapResponse
from app.schemas.project_schemas import ProjectRecommendationRequest, ProjectRecommendationResponse
from app.schemas.certification_schemas import (
    CertificationRecommendationRequest,
    CertificationRecommendationResponse,
)
from app.schemas.timeline_schemas import TimelinePredictionRequest, TimelinePredictionResponse
from app.schemas.career_role_schemas import CareerRole, CareerRoleListResponse

from app.services.skill_gap_service import analyze_skill_gap
from app.services.roadmap_service import generate_roadmap
from app.services.project_recommendation_service import recommend_projects
from app.services.certification_service import recommend_certifications
from app.services.timeline_service import predict_timeline
from app.services.career_role_service import get_all_role_names, get_role

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["Career Roadmap"])


@router.get(
    "/career-roles",
    response_model=CareerRoleListResponse,
    summary="List all available target career roles",
)
async def list_career_roles():
    roles = get_all_role_names()
    return CareerRoleListResponse(roles=roles, count=len(roles))


@router.get(
    "/career-roles/{role_name}",
    response_model=CareerRole,
    summary="Get full requirements (skills, tools, certifications, projects) for a role",
)
async def get_career_role(role_name: str):
    return get_role(role_name)


@router.post(
    "/skill-gap-analysis",
    response_model=SkillGapResponse,
    summary="Compare a user's current skills against a target role's requirements",
)
async def skill_gap_analysis(request: SkillGapRequest):
    """
    Phase 5: Skill Gap Analysis Engine.

    Matches user_skills against the target_role's required skills using
    exact, alias/synonym, fuzzy, and (if available) semantic matching, and
    returns matched_skills, missing_skills, and skill_match_percentage.
    """
    return analyze_skill_gap(request.user_skills, request.target_role)


@router.post(
    "/generate-roadmap",
    response_model=RoadmapResponse,
    summary="Generate a leveled (Beginner/Intermediate/Advanced) learning roadmap",
)
async def generate_roadmap_endpoint(request: RoadmapRequest):
    """
    Phase 6: Learning Roadmap Generator.

    Buckets the user's missing skills for target_role into Beginner,
    Intermediate, and Advanced levels with time estimates per level.
    """
    return generate_roadmap(request.user_skills, request.target_role)


@router.post(
    "/recommend-projects",
    response_model=ProjectRecommendationResponse,
    summary="Recommend hands-on projects to close the user's skill gap",
)
async def recommend_projects_endpoint(request: ProjectRecommendationRequest):
    """
    Phase 7: Project Recommendation Engine.

    For each missing skill, recommends curated hands-on projects, capped
    at max_projects and deduplicated by title.
    """
    return recommend_projects(
        user_skills=request.user_skills,
        target_role=request.target_role,
        max_projects=request.max_projects,
    )


@router.post(
    "/recommend-certifications",
    response_model=CertificationRecommendationResponse,
    summary="Recommend certifications for the target role, ranked by relevance to the user's gap",
)
async def recommend_certifications_endpoint(request: CertificationRecommendationRequest):
    """
    Phase 8: Certification Recommendation Engine.

    Returns certifications associated with target_role, ranked by how many
    of the user's missing skills each certification addresses and how well
    its difficulty level fits the user's current stage.
    """
    return recommend_certifications(
        target_role=request.target_role,
        user_skills=request.user_skills,
        max_certifications=request.max_certifications,
    )


@router.post(
    "/predict-timeline",
    response_model=TimelinePredictionResponse,
    summary="Estimate time to close the skill gap given hours available per week",
)
async def predict_timeline_endpoint(request: TimelinePredictionRequest):
    """
    Phase 9: Timeline Prediction.

    Estimates estimated_weeks/estimated_months to close the skill gap for
    target_role given hours_per_week, and returns a concrete week-by-week
    study plan.
    """
    return predict_timeline(
        user_skills=request.user_skills,
        target_role=request.target_role,
        hours_per_week=request.hours_per_week,
    )
