"""
SQLAlchemy ORM model representing a parsed resume record.
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.session import Base


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    # Owning user (nullable for backward compatibility with pre-auth uploads
    # and to allow anonymous/guest usage if the deployment permits it)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)

    # File metadata
    filename = Column(String(255), nullable=False)
    stored_path = Column(String(512), nullable=False)
    pages = Column(Integer, nullable=True)

    # Raw extracted text (kept for re-parsing / debugging)
    raw_text = Column(Text, nullable=True)

    # Parsed structured fields
    name = Column(String(255), nullable=True)
    email = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=True)

    # Lists / nested structures stored as JSON
    skills = Column(JSON, nullable=True, default=list)
    education = Column(JSON, nullable=True, default=list)
    projects = Column(JSON, nullable=True, default=list)
    certifications = Column(JSON, nullable=True, default=list)

    # Target role this resume was analyzed against (Phase 4+ usage)
    target_role = Column(String(255), nullable=True)

    # Resume scoring results (Phase 11), cached after scoring runs
    resume_score = Column(JSON, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    owner = relationship("User", back_populates="resumes")

    def __repr__(self):
        return f"<Resume id={self.id} filename={self.filename!r} name={self.name!r}>"
