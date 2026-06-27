"""
Database service layer (CRUD operations) for the Resume model.
Keeps SQLAlchemy session logic out of the API route handlers.

All read/update/delete operations are scoped to a user_id to enforce that
users can only access their own resumes (Phase 15 authentication integration).
"""

from sqlalchemy.orm import Session
from typing import Optional, Dict, List
from app.models.resume import Resume
from app.utils.exceptions import ResumeNotFoundError


def create_resume_record(
    db: Session,
    filename: str,
    stored_path: str,
    pages: int,
    raw_text: str,
    user_id: Optional[int] = None,
) -> Resume:
    """Insert a new resume row right after upload + text extraction (Phase 2)."""
    resume = Resume(
        filename=filename,
        stored_path=stored_path,
        pages=pages,
        raw_text=raw_text,
        user_id=user_id,
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)
    return resume


def update_parsed_fields(db: Session, resume_id: int, parsed_data: Dict, user_id: Optional[int] = None) -> Resume:
    """Update a resume row with structured fields extracted during parsing (Phase 3)."""
    resume = get_resume_by_id(db, resume_id, user_id=user_id)

    resume.name = parsed_data.get("name")
    resume.email = parsed_data.get("email")
    resume.phone = parsed_data.get("phone")
    resume.skills = parsed_data.get("skills", [])
    resume.education = parsed_data.get("education", [])
    resume.projects = parsed_data.get("projects", [])
    resume.certifications = parsed_data.get("certifications", [])

    db.commit()
    db.refresh(resume)
    return resume


def get_resume_by_id(db: Session, resume_id: int, user_id: Optional[int] = None) -> Resume:
    """
    Fetch a resume by id. If user_id is provided, the resume must belong to
    that user or ResumeNotFoundError is raised (this also hides the
    existence of other users' resumes rather than leaking a 403).
    """
    query = db.query(Resume).filter(Resume.id == resume_id)
    if user_id is not None:
        query = query.filter(Resume.user_id == user_id)
    resume = query.first()
    if not resume:
        raise ResumeNotFoundError(resume_id)
    return resume


def list_resumes(db: Session, user_id: Optional[int] = None, skip: int = 0, limit: int = 20) -> List[Resume]:
    query = db.query(Resume)
    if user_id is not None:
        query = query.filter(Resume.user_id == user_id)
    return query.order_by(Resume.created_at.desc()).offset(skip).limit(limit).all()


def update_target_role(db: Session, resume_id: int, target_role: str, user_id: Optional[int] = None) -> Resume:
    resume = get_resume_by_id(db, resume_id, user_id=user_id)
    resume.target_role = target_role
    db.commit()
    db.refresh(resume)
    return resume


def update_resume_score(db: Session, resume_id: int, score_data: Dict, user_id: Optional[int] = None) -> Resume:
    """Cache the Phase 11 resume scoring result on the resume row."""
    resume = get_resume_by_id(db, resume_id, user_id=user_id)
    resume.resume_score = score_data
    db.commit()
    db.refresh(resume)
    return resume


def delete_resume(db: Session, resume_id: int, user_id: Optional[int] = None) -> None:
    resume = get_resume_by_id(db, resume_id, user_id=user_id)
    db.delete(resume)
    db.commit()
