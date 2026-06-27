"""
Pydantic schemas for the Career Role database (Phase 4) and
related lookup responses.
"""

from pydantic import BaseModel, Field
from typing import List


class CareerRole(BaseModel):
    """Structured representation of a single career role's requirements."""
    role: str
    skills: List[str] = Field(default_factory=list)
    tools: List[str] = Field(default_factory=list)
    certifications: List[str] = Field(default_factory=list)
    projects: List[str] = Field(default_factory=list)

    class Config:
        from_attributes = True


class CareerRoleListResponse(BaseModel):
    roles: List[str]
    count: int
