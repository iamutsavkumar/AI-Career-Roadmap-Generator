"""
Pydantic schemas for Resume vs Job Description Matching (Phase 12).
"""

from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Dict, Any


class JobMatchRequest(BaseModel):
    """
    resume_data is the structured parsed-resume dict (as returned by
    /api/parse-resume/{id}); job_description is the raw pasted JD text.
    Accepting resume_data directly (rather than just a resume_id) lets the
    endpoint be used statelessly, matching the shape requested in the spec.
    """
    resume_data: Dict[str, Any] = Field(..., description="Structured parsed resume data")
    job_description: str = Field(..., min_length=10)

    @field_validator("job_description")
    @classmethod
    def jd_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("job_description must not be blank.")
        return v.strip()


class JobMatchResponse(BaseModel):
    match_percentage: float
    matched_keywords: List[str] = Field(default_factory=list)
    missing_keywords: List[str] = Field(default_factory=list)
    suggestions: List[str] = Field(default_factory=list)
    tfidf_similarity: float
    semantic_similarity: Optional[float] = None  # null if sentence-transformers unavailable
