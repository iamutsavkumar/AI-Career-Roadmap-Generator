"""
Pydantic schemas for the Timeline Prediction service (Phase 9).
"""

from pydantic import BaseModel, Field, field_validator
from typing import List


class TimelinePredictionRequest(BaseModel):
    user_skills: List[str] = Field(..., min_length=1)
    target_role: str = Field(..., min_length=1)
    hours_per_week: float = Field(..., gt=0, le=80, description="Hours per week the user can dedicate to learning")

    @field_validator("hours_per_week")
    @classmethod
    def reasonable_hours(cls, v):
        if v <= 0:
            raise ValueError("hours_per_week must be greater than 0")
        return v


class WeeklyPlanEntry(BaseModel):
    week: int
    level: str  # "Beginner" | "Intermediate" | "Advanced"
    focus_skills: List[str] = Field(default_factory=list)
    hours_allocated: float


class TimelinePredictionResponse(BaseModel):
    target_role: str
    hours_per_week: float
    total_estimated_hours: float
    estimated_weeks: int
    estimated_months: float
    weekly_plan: List[WeeklyPlanEntry] = Field(default_factory=list)
