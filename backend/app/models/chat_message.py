"""
SQLAlchemy ORM model for AI Career Coach chat history (Phase 14, persisted
per Phase 19). Each row is a single message; conversation memory is
reconstructed by querying all messages for a user (optionally scoped by
session_id) ordered by created_at.
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.session import Base


class ChatMessage(Base):
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    # Groups messages into distinct conversations; a new session_id starts a
    # fresh memory context while still preserving full history per user.
    session_id = Column(String(64), nullable=False, index=True)

    role = Column(String(20), nullable=False)  # "user" | "assistant"
    content = Column(Text, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    owner = relationship("User", back_populates="chat_messages")

    def __repr__(self):
        return f"<ChatMessage id={self.id} role={self.role} session={self.session_id}>"
