"""
Lazy-loaded singleton for the sentence-transformers semantic similarity model.

This is treated as an OPTIONAL enhancement layer on top of alias-based and
RapidFuzz matching, mirroring the spaCy fallback pattern used in the resume
parser (Part 1). If sentence-transformers / torch are not installed in the
deployment environment (e.g. disk- or memory-constrained containers), the
skill gap engine still works correctly using alias + fuzzy matching alone —
it just skips the extra semantic-similarity pass.
"""

import logging
from typing import Optional
from app.config import settings

logger = logging.getLogger(__name__)

_model = None
_load_attempted = False
_AVAILABLE: Optional[bool] = None


def is_semantic_matching_available() -> bool:
    """Check (and cache) whether sentence-transformers can actually be imported here."""
    global _AVAILABLE
    if _AVAILABLE is None:
        try:
            import sentence_transformers  # noqa: F401
            _AVAILABLE = True
        except ImportError:
            _AVAILABLE = False
            logger.info(
                "sentence-transformers is not installed; skill matching will "
                "use alias + fuzzy matching only (semantic pass skipped)."
            )
    return _AVAILABLE


def get_embedding_model():
    """
    Return the cached SentenceTransformer model, loading it on first call.
    Returns None if the library isn't installed or the model fails to load,
    allowing callers to gracefully skip the semantic-matching pass.
    """
    global _model, _load_attempted

    if not is_semantic_matching_available():
        return None

    if _model is None and not _load_attempted:
        _load_attempted = True
        try:
            from sentence_transformers import SentenceTransformer
            _model = SentenceTransformer(settings.SENTENCE_TRANSFORMER_MODEL)
            logger.info(f"Loaded sentence-transformer model: {settings.SENTENCE_TRANSFORMER_MODEL}")
        except Exception as e:
            logger.warning(f"Failed to load sentence-transformer model: {e}")
            _model = None

    return _model
