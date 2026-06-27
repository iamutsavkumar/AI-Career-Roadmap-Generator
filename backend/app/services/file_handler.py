"""
Utility functions for handling uploaded files:
validation (type, size, emptiness) and safe storage to disk.
"""

import os
import uuid
import shutil
from fastapi import UploadFile
from app.config import settings
from app.utils.exceptions import InvalidFileTypeError, FileTooLargeError, EmptyFileError


def validate_file_extension(filename: str) -> None:
    """Raise InvalidFileTypeError if the file extension is not allowed."""
    if not filename:
        raise InvalidFileTypeError("Filename is missing.")

    ext = os.path.splitext(filename)[1].lower()
    if ext not in settings.allowed_extensions_list:
        allowed = ", ".join(settings.allowed_extensions_list)
        raise InvalidFileTypeError(
            f"Invalid file type '{ext}'. Allowed type(s): {allowed}"
        )


def validate_file_size(file_bytes: bytes) -> None:
    """Raise FileTooLargeError or EmptyFileError based on byte length."""
    if len(file_bytes) == 0:
        raise EmptyFileError()

    if len(file_bytes) > settings.max_file_size_bytes:
        raise FileTooLargeError(
            f"File exceeds the maximum allowed size of {settings.MAX_FILE_SIZE_MB} MB."
        )


def generate_safe_filename(original_filename: str) -> str:
    """Generate a collision-safe filename while preserving the original extension."""
    ext = os.path.splitext(original_filename)[1].lower()
    unique_id = uuid.uuid4().hex
    return f"{unique_id}{ext}"


def save_upload_to_disk(file_bytes: bytes, safe_filename: str) -> str:
    """
    Persist raw bytes to the configured upload directory.
    Returns the absolute path of the stored file.
    """
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    destination_path = os.path.join(settings.UPLOAD_DIR, safe_filename)

    with open(destination_path, "wb") as f:
        f.write(file_bytes)

    return os.path.abspath(destination_path)


async def read_and_validate_upload(upload_file: UploadFile) -> bytes:
    """
    Validate extension, read bytes, validate size.
    Returns the raw file bytes if all checks pass.
    """
    validate_file_extension(upload_file.filename)
    file_bytes = await upload_file.read()
    validate_file_size(file_bytes)
    return file_bytes


def delete_file_safely(path: str) -> None:
    """Best-effort delete; never raises if the file is already gone."""
    try:
        if path and os.path.exists(path):
            os.remove(path)
    except OSError:
        pass
