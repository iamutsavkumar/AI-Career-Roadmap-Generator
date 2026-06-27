"""
PDF text extraction service.

Strategy:
- Primary extraction via pdfplumber (better layout/text fidelity).
- Falls back to PyPDF2 if pdfplumber fails or yields no text
  (e.g. certain malformed PDFs).
"""

import logging
import pdfplumber
from PyPDF2 import PdfReader
from io import BytesIO
from typing import Tuple
from app.utils.exceptions import PDFExtractionError

logger = logging.getLogger(__name__)


def _extract_with_pdfplumber(file_bytes: bytes) -> Tuple[str, int]:
    """Extract text and page count using pdfplumber. Raises on failure."""
    text_parts = []
    with pdfplumber.open(BytesIO(file_bytes)) as pdf:
        page_count = len(pdf.pages)
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            text_parts.append(page_text)
    return "\n".join(text_parts).strip(), page_count


def _extract_with_pypdf2(file_bytes: bytes) -> Tuple[str, int]:
    """Extract text and page count using PyPDF2. Raises on failure."""
    reader = PdfReader(BytesIO(file_bytes))
    page_count = len(reader.pages)
    text_parts = []
    for page in reader.pages:
        page_text = page.extract_text() or ""
        text_parts.append(page_text)
    return "\n".join(text_parts).strip(), page_count


def extract_text_from_pdf(file_bytes: bytes) -> Tuple[str, int]:
    """
    Extract plain text and page count from PDF bytes.

    Returns:
        (extracted_text, page_count)

    Raises:
        PDFExtractionError if both extraction strategies fail or
        produce no usable text.
    """
    # Try pdfplumber first
    try:
        text, page_count = _extract_with_pdfplumber(file_bytes)
        if text:
            return text, page_count
        logger.warning("pdfplumber extracted empty text; falling back to PyPDF2.")
    except Exception as e:
        logger.warning(f"pdfplumber extraction failed: {e}. Falling back to PyPDF2.")

    # Fallback to PyPDF2
    try:
        text, page_count = _extract_with_pypdf2(file_bytes)
        if text:
            return text, page_count
        raise PDFExtractionError(
            "No extractable text found in PDF. The file may be a scanned "
            "image without OCR, or it may be corrupted."
        )
    except PDFExtractionError:
        raise
    except Exception as e:
        logger.error(f"PyPDF2 extraction failed: {e}")
        raise PDFExtractionError(f"Could not extract text from PDF: {str(e)}")
