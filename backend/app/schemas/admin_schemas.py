"""
Pydantic schemas for the Admin Panel (Phase 20).
"""

from pydantic import BaseModel, Field
from typing import List


class RolePopularityEntry(BaseModel):
    target_role: str
    count: int


class AdminStatsResponse(BaseModel):
    total_users: int
    active_users: int
    total_resumes: int
    total_roadmaps: int
    total_interview_sessions: int
    total_chat_messages: int
    resumes_uploaded_last_7_days: int
    new_users_last_7_days: int
    popular_target_roles: List[RolePopularityEntry] = Field(default_factory=list)
    average_resume_score: float = 0.0
