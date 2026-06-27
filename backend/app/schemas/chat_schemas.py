"""
Pydantic schemas for the AI Career Coach Chatbot (Phase 14).
"""

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    session_id: Optional[str] = Field(
        default=None,
        description="Groups messages into one conversation. Omit to start a new session.",
    )
    # Optional context that lets the coach give grounded advice instead of
    # generic platitudes -- mirrors what the rest of the platform already knows.
    target_role: Optional[str] = None
    user_skills: Optional[List[str]] = None


class ChatMessageOut(BaseModel):
    role: str  # "user" | "assistant"
    content: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    history: List[ChatMessageOut] = Field(default_factory=list)


class ChatHistoryResponse(BaseModel):
    session_id: str
    messages: List[ChatMessageOut] = Field(default_factory=list)
