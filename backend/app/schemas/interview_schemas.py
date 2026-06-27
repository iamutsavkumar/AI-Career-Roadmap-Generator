"""
Pydantic schemas for the Interview Question Generator (Phase 13).
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class InterviewQuestionRequest(BaseModel):
    target_role: str = Field(..., min_length=1)
    user_skills: List[str] = Field(default_factory=list)
    resume_data: Optional[Dict[str, Any]] = None  # optional, enables project-specific questions
    difficulty: Optional[str] = Field(
        default=None,
        description="Beginner | Intermediate | Advanced. If omitted, questions span all levels.",
    )


class InterviewQuestion(BaseModel):
    question: str
    difficulty: str  # Beginner | Intermediate | Advanced
    topic: Optional[str] = None  # which skill/topic this question targets, if applicable


class InterviewQuestionResponse(BaseModel):
    target_role: str
    technical: List[InterviewQuestion] = Field(default_factory=list)
    behavioral: List[InterviewQuestion] = Field(default_factory=list)
    project: List[InterviewQuestion] = Field(default_factory=list)
    hr: List[InterviewQuestion] = Field(default_factory=list)
