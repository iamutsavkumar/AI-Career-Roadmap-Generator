"""
Pydantic schemas for the Skill Gap Analysis Engine (Phase 5).
"""

from pydantic import BaseModel, Field, field_validator
from typing import List, Dict, Optional


class SkillGapRequest(BaseModel):
    user_skills: List[str] = Field(..., min_length=1, description="Skills the user currently has")
    target_role: str = Field(..., min_length=1, description="The career role the user is targeting")

    @field_validator("user_skills")
    @classmethod
    def non_empty_skills(cls, v):
        cleaned = [s.strip() for s in v if s.strip()]
        if not cleaned:
            raise ValueError("user_skills must contain at least one non-empty skill")
        return cleaned

    @field_validator("target_role")
    @classmethod
    def non_empty_role(cls, v):
        if not v.strip():
            raise ValueError("target_role must not be empty")
        return v.strip()


class MatchedSkill(BaseModel):
    """A required skill that the user already has, with how it was matched."""
    skill: str
    matched_user_input: str
    match_type: str  # "exact" | "alias" | "fuzzy" | "semantic"
    confidence: float  # 0.0 - 1.0


class SkillGapResponse(BaseModel):
    target_role: str
    matched_skills: List[str]
    missing_skills: List[str]
    skill_match_percentage: float
    match_details: List[MatchedSkill] = Field(default_factory=list)
    total_required_skills: int
