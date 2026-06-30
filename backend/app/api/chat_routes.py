"""
API routes for the AI Career Coach Chatbot (Phase 14).

Endpoints:
    POST /api/chat                       -> send a message, get a reply (with memory)
    GET  /api/chat/sessions              -> list this user's conversation session ids
    GET  /api/chat/sessions/{session_id} -> full message history for one session
"""

import logging
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.user import User
from app.dependencies.auth_dependencies import get_current_user
from app.schemas.chat_schemas import ChatRequest, ChatResponse, ChatHistoryResponse, ChatMessageOut
from app.services.chat_service import send_chat_message, get_chat_history, list_chat_sessions

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["AI Career Coach"])


@router.post(
    "/chat",
    response_model=ChatResponse,
    summary="Send a message to the AI Career Coach",
)
async def chat(
    payload: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Phase 14: AI Career Coach Chatbot.

    Sends `message` to the configured LLM provider (OpenAI or Gemini,
    selected via LLM_PROVIDER) with full conversation memory for the given
    session_id (a new one is generated if omitted). Optionally grounds the
    coach's context with target_role / user_skills.

    Returns 503 if the selected provider has no API key configured.
    """
    return send_chat_message(
        db=db,
        user_id=current_user.id,
        message=payload.message,
        session_id=payload.session_id,
        target_role=payload.target_role,
        user_skills=payload.user_skills,
    )


@router.get(
    "/chat/sessions",
    summary="List this user's chat session ids",
)
async def list_sessions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return {"sessions": list_chat_sessions(db, current_user.id)}


@router.get(
    "/chat/sessions/{session_id}",
    response_model=ChatHistoryResponse,
    summary="Get full message history for a chat session",
)
async def get_session_history(
    session_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    messages = get_chat_history(db, current_user.id, session_id)
    return ChatHistoryResponse(
        session_id=session_id,
        messages=[ChatMessageOut.model_validate(m) for m in messages],
    )
