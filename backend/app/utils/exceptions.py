"""
Custom exception types used across the application.
These are caught by handlers registered in main.py and converted
into clean, consistent JSON error responses.
"""


class AppException(Exception):
    """Base exception for all application-specific errors."""

    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class InvalidFileTypeError(AppException):
    def __init__(self, message: str = "Invalid file type. Only PDF files are supported."):
        super().__init__(message, status_code=400)


class FileTooLargeError(AppException):
    def __init__(self, message: str = "File exceeds the maximum allowed size."):
        super().__init__(message, status_code=413)


class EmptyFileError(AppException):
    def __init__(self, message: str = "Uploaded file is empty."):
        super().__init__(message, status_code=400)


class PDFExtractionError(AppException):
    def __init__(self, message: str = "Failed to extract text from PDF."):
        super().__init__(message, status_code=422)


class ResumeNotFoundError(AppException):
    def __init__(self, resume_id: int):
        super().__init__(f"Resume with id {resume_id} was not found.", status_code=404)


class ParsingError(AppException):
    def __init__(self, message: str = "Failed to parse resume content."):
        super().__init__(message, status_code=422)
