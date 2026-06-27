"""
SQLAlchemy ORM model for a saved/generated career roadmap (Phase 19).

Persisting roadmaps (rather than only computing them on-the-fly) is what
makes Phase 18's progress tracking possible: a user needs a stable
roadmap_id to attach per-skill progress state to.
"""

from sqlalchemy import Column, Integer, String, DateTime, JSON, ForeignKey, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.session import Base


class Roadmap(Base):
    __tablename__ = "roadmaps"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    target_role = Column(String(255), nullable=False)
    user_skills_snapshot = Column(JSON, nullable=False, default=list)

    beginner_skills = Column(JSON, nullable=False, default=list)
    intermediate_skills = Column(JSON, nullable=False, default=list)
    advanced_skills = Column(JSON, nullable=False, default=list)

    total_estimated_weeks = Column(Integer, nullable=True)
    hours_per_week = Column(Float, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    owner = relationship("User", back_populates="roadmaps")
    progress_entries = relationship("SkillProgress", back_populates="roadmap", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Roadmap id={self.id} user_id={self.user_id} target_role={self.target_role!r}>"
