"""
Pydantic schemas for Roadmap Progress Tracking (Phase 18).
"""

from pydantic import BaseModel, Field, field_validator
from typing import List, Optional
from datetime import datetime


class SaveRoadmapRequest(BaseModel):
    """Persist a generated roadmap so progress can be tracked against it."""
    target_role: str = Field(..., min_length=1)
    user_skills: List[str] = Field(..., min_length=1)
    hours_per_week: Optional[float] = Field(default=None, gt=0, le=80)


class SkillProgressUpdateRequest(BaseModel):
    skill_name: str = Field(..., min_length=1)
    status: str = Field(..., description="Not Started | In Progress | Completed")

    @field_validator("status")
    @classmethod
    def valid_status(cls, v: str) -> str:
        valid = {"Not Started", "In Progress", "Completed"}
        if v not in valid:
            raise ValueError(f"status must be one of: {', '.join(valid)}")
        return v


class SkillProgressOut(BaseModel):
    id: int
    skill_name: str
    level: Optional[str] = None
    status: str

    class Config:
        from_attributes = True

    @field_validator("status", mode="before")
    @classmethod
    def coerce_enum(cls, v):
        # SQLAlchemy returns the ProgressStatus enum member; expose its value.
        return v.value if hasattr(v, "value") else v


class RoadmapOut(BaseModel):
    id: int
    target_role: str
    user_skills_snapshot: List[str] = Field(default_factory=list)
    beginner_skills: List[str] = Field(default_factory=list)
    intermediate_skills: List[str] = Field(default_factory=list)
    advanced_skills: List[str] = Field(default_factory=list)
    total_estimated_weeks: Optional[int] = None
    hours_per_week: Optional[float] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class RoadmapProgressResponse(BaseModel):
    roadmap: RoadmapOut
    progress: List[SkillProgressOut] = Field(default_factory=list)
    completion_percentage: float
    completed_count: int
    in_progress_count: int
    not_started_count: int
    total_skills: int
