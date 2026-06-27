"""
Pydantic schemas for the Learning Roadmap Generator (Phase 6).
"""

from pydantic import BaseModel, Field
from typing import List


class RoadmapRequest(BaseModel):
    user_skills: List[str] = Field(..., min_length=1)
    target_role: str = Field(..., min_length=1)


class RoadmapLevel(BaseModel):
    level: str  # "Beginner" | "Intermediate" | "Advanced"
    skills: List[str] = Field(default_factory=list)
    estimated_weeks: int = 0


class RoadmapResponse(BaseModel):
    target_role: str
    beginner: RoadmapLevel
    intermediate: RoadmapLevel
    advanced: RoadmapLevel
    total_estimated_weeks: int
