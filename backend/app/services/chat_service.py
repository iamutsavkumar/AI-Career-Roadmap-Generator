"""
AI Career Coach Chatbot (Phase 14).

Conversation memory is implemented via persistent storage (the
ChatMessage model) rather than in-process memory, so it survives server
restarts and works correctly across multiple backend instances/workers.
Each request:
  1. Loads the last N messages for (user_id, session_id) from the DB.
  2. Builds a LangChain message list: system prompt + history + new message.
  3. Calls the configured chat model (OpenAI or Gemini, via llm_client).
  4. Persists both the user's message and the assistant's reply.

The system prompt is grounded with the platform's own context (target_role,
user_skills) when provided, so the coach gives specific advice rather than
generic career platitudes.
"""

import logging
import uuid
from typing import List, Optional
from sqlalchemy.orm import Session

from app.models.chat_message import ChatMessage
from app.config import settings
from app.utils.llm_client import get_chat_model, LLMProviderError
from app.schemas.chat_schemas import ChatResponse, ChatMessageOut

logger = logging.getLogger(__name__)

BASE_SYSTEM_PROMPT = """You are an AI Career Coach for an AI Career Roadmap Generator platform.
You help users with: career guidance, learning recommendations, project suggestions,
resume improvement, and interview preparation.

Be specific and actionable rather than generic. When you don't have enough
context about the user's background to answer precisely, ask a clarifying
question. Keep responses focused and conversational -- a few short
paragraphs or a short list, not an essay, unless the user asks for depth."""


def _build_system_prompt(target_role: Optional[str], user_skills: Optional[List[str]]) -> str:
    context_lines = []
    if target_role:
        context_lines.append(f"The user's target career role is: {target_role}.")
    if user_skills:
        context_lines.append(f"The user's current skills include: {', '.join(user_skills)}.")

    if context_lines:
        return BASE_SYSTEM_PROMPT + "\n\nContext about this user:\n" + "\n".join(context_lines)
    return BASE_SYSTEM_PROMPT


def _load_recent_history(db: Session, user_id: int, session_id: str, limit: int) -> List[ChatMessage]:
    return (
        db.query(ChatMessage)
        .filter(ChatMessage.user_id == user_id, ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at.asc())
        .limit(limit)
        .all()
    )


def _save_message(db: Session, user_id: int, session_id: str, role: str, content: str) -> ChatMessage:
    msg = ChatMessage(user_id=user_id, session_id=session_id, role=role, content=content)
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg


def send_chat_message(
    db: Session,
    user_id: int,
    message: str,
    session_id: Optional[str] = None,
    target_role: Optional[str] = None,
    user_skills: Optional[List[str]] = None,
) -> ChatResponse:
    """
    Send a message to the AI Career Coach and get a reply, with persistent
    per-session conversation memory.
    """
    from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

    session_id = session_id or uuid.uuid4().hex

    # Load existing history BEFORE saving the new user message, so it isn't duplicated
    history = _load_recent_history(db, user_id, session_id, settings.CHAT_HISTORY_MAX_MESSAGES)

    # Persist the user's new message
    _save_message(db, user_id, session_id, role="user", content=message)

    chat_model = get_chat_model()  # raises LLMNotConfiguredError if unset

    langchain_messages = [SystemMessage(content=_build_system_prompt(target_role, user_skills))]
    for h in history:
        if h.role == "user":
            langchain_messages.append(HumanMessage(content=h.content))
        else:
            langchain_messages.append(AIMessage(content=h.content))
    langchain_messages.append(HumanMessage(content=message))

    try:
        result = chat_model.invoke(langchain_messages)
        reply_text = result.content
    except Exception as e:
        logger.error(f"LLM provider call failed: {e}")
        raise LLMProviderError(str(e))

    _save_message(db, user_id, session_id, role="assistant", content=reply_text)

    full_history = _load_recent_history(db, user_id, session_id, settings.CHAT_HISTORY_MAX_MESSAGES + 2)

    return ChatResponse(
        session_id=session_id,
        reply=reply_text,
        history=[ChatMessageOut.model_validate(m) for m in full_history],
    )


def get_chat_history(db: Session, user_id: int, session_id: str) -> List[ChatMessage]:
    return (
        db.query(ChatMessage)
        .filter(ChatMessage.user_id == user_id, ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at.asc())
        .all()
    )


def list_chat_sessions(db: Session, user_id: int) -> List[str]:
    """Return distinct session_ids for a user, most recent first."""
    rows = (
        db.query(ChatMessage.session_id)
        .filter(ChatMessage.user_id == user_id)
        .distinct()
        .all()
    )
    return [r[0] for r in rows]
