"""
Lazy-loaded singleton for the spaCy NLP model.
Loading spaCy models is expensive, so we load once and reuse
across requests within the process lifetime.
"""

import logging
import spacy
from app.config import settings

logger = logging.getLogger(__name__)

_nlp = None


def get_nlp():
    """Return the cached spaCy pipeline, loading it on first call."""
    global _nlp
    if _nlp is None:
        try:
            _nlp = spacy.load(settings.SPACY_MODEL)
            logger.info(f"Loaded spaCy model: {settings.SPACY_MODEL}")
        except OSError:
            # Model not downloaded; download it at runtime as a fallback.
            logger.warning(
                f"spaCy model '{settings.SPACY_MODEL}' not found locally. "
                "Attempting download..."
            )
            from spacy.cli import download as spacy_download
            spacy_download(settings.SPACY_MODEL)
            _nlp = spacy.load(settings.SPACY_MODEL)
    return _nlp
