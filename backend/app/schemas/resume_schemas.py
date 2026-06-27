"""
Pydantic schemas for resume upload, extraction, and parsing endpoints.
These define the request/response contracts for the API layer.
"""

from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import List, Optional, Dict, Any
from datetime import datetime


# ---------- Phase 2: Upload & Extraction ----------

class ResumeUploadResponse(BaseModel):
    """Response returned immediately after uploading + extracting raw text from a PDF."""
    resume_id: int
    filename: str
    pages: int
    text: str
    text_length: int

    class Config:
        from_attributes = True


# ---------- Phase 3: Structured Parsing ----------

class EducationEntry(BaseModel):
    institution: Optional[str] = None
    degree: Optional[str] = None
    field_of_study: Optional[str] = None
    start_year: Optional[str] = None
    end_year: Optional[str] = None
    raw_text: Optional[str] = None


class ProjectEntry(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    technologies: List[str] = Field(default_factory=list)
    raw_text: Optional[str] = None


class CertificationEntry(BaseModel):
    name: Optional[str] = None
    issuer: Optional[str] = None
    year: Optional[str] = None
    raw_text: Optional[str] = None


class ParsedResumeData(BaseModel):
    """Structured representation of a parsed resume."""
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    skills: List[str] = Field(default_factory=list)
    education: List[EducationEntry] = Field(default_factory=list)
    projects: List[ProjectEntry] = Field(default_factory=list)
    certifications: List[CertificationEntry] = Field(default_factory=list)


class ResumeParseResponse(BaseModel):
    """Full response after parsing a resume into structured fields."""
    resume_id: int
    filename: str
    parsed_data: ParsedResumeData

    class Config:
        from_attributes = True


class ResumeRecord(BaseModel):
    """Full DB-backed representation of a resume, for GET endpoints."""
    id: int
    filename: str
    pages: Optional[int] = None
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    skills: List[str] = Field(default_factory=list)
    education: List[Dict[str, Any]] = Field(default_factory=list)
    projects: List[Dict[str, Any]] = Field(default_factory=list)
    certifications: List[Dict[str, Any]] = Field(default_factory=list)
    target_role: Optional[str] = None
    resume_score: Optional[Dict[str, Any]] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ---------- Generic Error Schema ----------

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
