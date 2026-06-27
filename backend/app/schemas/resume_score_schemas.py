"""
Pydantic schemas for the AI Resume Scoring System (Phase 11).
"""

from pydantic import BaseModel, Field
from typing import List, Optional


class ResumeScoreRequest(BaseModel):
    """
    Score an already-parsed resume. If target_role is provided, the skills
    score is computed relative to that role's requirements (via the Phase 5
    skill gap engine); otherwise it falls back to a role-agnostic breadth
    heuristic.
    """
    target_role: Optional[str] = None


class ScoreBreakdownItem(BaseModel):
    label: str
    score: float  # 0-100
    weight: float  # 0-1, how much this contributes to overall_score
    explanation: str


class ResumeScoreResponse(BaseModel):
    resume_id: int
    overall_score: float
    skills_score: float
    projects_score: float
    education_score: float
    certification_score: float
    completeness_score: float
    quality_score: float
    breakdown: List[ScoreBreakdownItem] = Field(default_factory=list)
    strengths: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
