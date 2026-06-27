"""
SQLAlchemy ORM model for tracking a user's progress on individual skills
within a roadmap (Phase 18 Roadmap Progress Tracking).
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, UniqueConstraint, Enum as SAEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.database.session import Base


class ProgressStatus(str, enum.Enum):
    NOT_STARTED = "Not Started"
    IN_PROGRESS = "In Progress"
    COMPLETED = "Completed"


class SkillProgress(Base):
    __tablename__ = "skill_progress"
    __table_args__ = (
        UniqueConstraint("roadmap_id", "skill_name", name="uq_roadmap_skill"),
    )

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    roadmap_id = Column(Integer, ForeignKey("roadmaps.id", ondelete="CASCADE"), nullable=False, index=True)

    skill_name = Column(String(255), nullable=False)
    level = Column(String(50), nullable=True)  # Beginner / Intermediate / Advanced, for analytics grouping
    status = Column(
        SAEnum(ProgressStatus, native_enum=False, length=20),
        nullable=False,
        default=ProgressStatus.NOT_STARTED,
    )

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    owner = relationship("User", back_populates="progress_entries")
    roadmap = relationship("Roadmap", back_populates="progress_entries")

    def __repr__(self):
        return f"<SkillProgress skill={self.skill_name!r} status={self.status}>"
