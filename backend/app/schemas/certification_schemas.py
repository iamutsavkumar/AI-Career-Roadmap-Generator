"""
Pydantic schemas for the Certification Recommendation Engine (Phase 8).
"""

from pydantic import BaseModel, Field
from typing import List, Optional


class CertificationRecommendationRequest(BaseModel):
    target_role: str = Field(..., min_length=1)
    user_skills: List[str] = Field(default_factory=list)
    max_certifications: Optional[int] = Field(default=10, ge=1, le=50)


class RecommendedCertification(BaseModel):
    name: str
    provider: str
    url: str
    level: str
    relevant_skills: List[str] = Field(default_factory=list)
    relevance_score: float  # 0.0 - 1.0, higher = more aligned with the user's current gap


class CertificationRecommendationResponse(BaseModel):
    target_role: str
    recommended_certifications: List[RecommendedCertification]
