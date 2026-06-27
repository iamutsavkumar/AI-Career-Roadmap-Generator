"""
SQLAlchemy ORM model for a generated interview question session (Phase 13,
persisted per Phase 19).
"""

from sqlalchemy import Column, Integer, String, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.session import Base


class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    target_role = Column(String(255), nullable=False)
    difficulty = Column(String(50), nullable=True)

    technical_questions = Column(JSON, nullable=False, default=list)
    behavioral_questions = Column(JSON, nullable=False, default=list)
    project_questions = Column(JSON, nullable=False, default=list)
    hr_questions = Column(JSON, nullable=False, default=list)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    owner = relationship("User", back_populates="interview_sessions")

    def __repr__(self):
        return f"<InterviewSession id={self.id} target_role={self.target_role!r}>"
