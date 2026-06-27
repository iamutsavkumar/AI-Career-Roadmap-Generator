"""
Pydantic schemas for the Project Recommendation Engine (Phase 7).
"""

from pydantic import BaseModel, Field
from typing import List, Optional


class ProjectRecommendationRequest(BaseModel):
    user_skills: List[str] = Field(..., min_length=1)
    target_role: str = Field(..., min_length=1)
    max_projects: Optional[int] = Field(default=6, ge=1, le=20)


class RecommendedProject(BaseModel):
    title: str
    difficulty: str
    skills_gained: List[str] = Field(default_factory=list)
    estimated_weeks: int
    addresses_missing_skill: str  # which missing skill this project was recommended for


class ProjectRecommendationResponse(BaseModel):
    target_role: str
    missing_skills_considered: List[str]
    recommended_projects: List[RecommendedProject]
