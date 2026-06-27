"""
API routes for resume upload, text extraction, and structured parsing.

Endpoints:
    POST   /api/upload-resume       -> Phase 2: upload PDF, extract raw text
    POST   /api/parse-resume/{id}   -> Phase 3: parse stored resume into structured fields
    GET    /api/resumes/{id}        -> fetch a single resume record
    GET    /api/resumes             -> list resume records
    DELETE /api/resumes/{id}        -> delete a resume record + its file

All endpoints require authentication (Phase 15) and are scoped to the
current user: a user can only see, parse, or delete their own resumes.
"""

import logging
from fastapi import APIRouter, UploadFile, File, Depends, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.user import User
from app.dependencies.auth_dependencies import get_current_user
from app.schemas.resume_schemas import (
    ResumeUploadResponse,
    ResumeParseResponse,
    ParsedResumeData,
    ResumeRecord,
)
from app.services.file_handler import (
    read_and_validate_upload,
    generate_safe_filename,
    save_upload_to_disk,
    delete_file_safely,
)
from app.services.pdf_service import extract_text_from_pdf
from app.services.resume_parser_service import parse_resume_text
from app.services.resume_db_service import (
    create_resume_record,
    update_parsed_fields,
    get_resume_by_id,
    list_resumes,
    delete_resume,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["Resume"])


@router.post(
    "/upload-resume",
    response_model=ResumeUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a resume PDF and extract raw text",
)
async def upload_resume(
    file: UploadFile = File(..., description="Resume file in PDF format"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Phase 2: Resume Upload System.

    - Validates the uploaded file is a PDF and within size limits.
    - Stores the file on disk under a unique, collision-safe name.
    - Extracts raw text and page count from the PDF.
    - Persists a resume record (owned by the current user) and returns the
      extracted text.
    """
    # 1. Validate + read file bytes
    file_bytes = await read_and_validate_upload(file)

    # 2. Save to disk with a safe unique filename
    safe_filename = generate_safe_filename(file.filename)
    stored_path = save_upload_to_disk(file_bytes, safe_filename)

    # 3. Extract text from the PDF
    text, pages = extract_text_from_pdf(file_bytes)

    # 4. Persist record, owned by the current user
    resume = create_resume_record(
        db=db,
        filename=file.filename,
        stored_path=stored_path,
        pages=pages,
        raw_text=text,
        user_id=current_user.id,
    )

    return ResumeUploadResponse(
        resume_id=resume.id,
        filename=resume.filename,
        pages=resume.pages,
        text=resume.raw_text,
        text_length=len(resume.raw_text or ""),
    )


@router.post(
    "/parse-resume/{resume_id}",
    response_model=ResumeParseResponse,
    summary="Parse a previously uploaded resume into structured fields",
)
async def parse_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Phase 3: Resume Parser.

    Retrieves the stored raw text for a given resume_id (must belong to the
    current user), runs the extraction pipeline (name, email, phone, skills,
    education, projects, certifications), and persists the structured result.
    """
    resume = get_resume_by_id(db, resume_id, user_id=current_user.id)

    parsed_dict = parse_resume_text(resume.raw_text)

    updated_resume = update_parsed_fields(db, resume_id, parsed_dict, user_id=current_user.id)

    parsed_data = ParsedResumeData(
        name=updated_resume.name,
        email=updated_resume.email,
        phone=updated_resume.phone,
        skills=updated_resume.skills or [],
        education=updated_resume.education or [],
        projects=updated_resume.projects or [],
        certifications=updated_resume.certifications or [],
    )

    return ResumeParseResponse(
        resume_id=updated_resume.id,
        filename=updated_resume.filename,
        parsed_data=parsed_data,
    )


@router.get(
    "/resumes/{resume_id}",
    response_model=ResumeRecord,
    summary="Get a single resume record by ID",
)
async def get_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_resume_by_id(db, resume_id, user_id=current_user.id)


@router.get(
    "/resumes",
    response_model=list[ResumeRecord],
    summary="List resume records for the current user",
)
async def get_resumes(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_resumes(db, user_id=current_user.id, skip=skip, limit=limit)


@router.delete(
    "/resumes/{resume_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a resume record and its stored file",
)
async def remove_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    resume = get_resume_by_id(db, resume_id, user_id=current_user.id)
    delete_file_safely(resume.stored_path)
    delete_resume(db, resume_id, user_id=current_user.id)
    return None
