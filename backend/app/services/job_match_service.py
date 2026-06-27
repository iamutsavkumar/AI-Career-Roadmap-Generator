"""
Resume vs Job Description Matching (Phase 12).

Combines two complementary signals:

1. TF-IDF + cosine similarity over the full resume text vs. the full job
   description text -- captures overall lexical/topical overlap.
2. Keyword-level matching against the skills taxonomy (reusing Part 1's
   alias table) -- extracts which *specific* skills the JD asks for and
   which of those the resume actually has, giving the human-readable
   matched_keywords / missing_keywords the spec asks for.
3. Optional sentence-transformer semantic similarity (same lazy-loaded
   model as Phase 5) as an extra signal when available, exposed separately
   rather than silently blended in, since it's an optional enhancement.

match_percentage is a blend of the TF-IDF similarity and the keyword
coverage ratio, since pure TF-IDF similarity tends to under-score short,
keyword-dense resumes against long prose job descriptions.
"""

import logging
import re
from typing import Dict, List, Any, Optional

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.utils.skills_taxonomy import ALIAS_LOOKUP
from app.utils.embedding_loader import get_embedding_model
from app.schemas.job_match_schemas import JobMatchResponse

logger = logging.getLogger(__name__)


def _extract_skills_from_text(text: str) -> List[str]:
    """Reuse the same word-boundary alias matching approach as the Phase 5 skill gap engine."""
    text_lower = text.lower()
    found = set()
    for alias, canonical in ALIAS_LOOKUP.items():
        pattern = r"(?<![a-zA-Z0-9+#])" + re.escape(alias) + r"(?![a-zA-Z0-9+#])"
        if re.search(pattern, text_lower):
            found.add(canonical)
    return sorted(found)


def _resume_text_blob(resume_data: Dict[str, Any]) -> str:
    """
    Build a single text blob from structured resume_data for TF-IDF
    comparison, since resume_data is structured JSON rather than raw text.
    """
    parts = []

    skills = resume_data.get("skills") or []
    if skills:
        parts.append(" ".join(skills))

    for project in (resume_data.get("projects") or []):
        if isinstance(project, dict):
            parts.append(project.get("title") or "")
            parts.append(project.get("description") or "")
            parts.append(" ".join(project.get("technologies") or []))

    for edu in (resume_data.get("education") or []):
        if isinstance(edu, dict):
            parts.append(edu.get("degree") or "")
            parts.append(edu.get("institution") or "")

    for cert in (resume_data.get("certifications") or []):
        if isinstance(cert, dict):
            parts.append(cert.get("name") or "")

    if resume_data.get("name"):
        parts.append(resume_data["name"])

    return " ".join(p for p in parts if p).strip()


def _tfidf_cosine_similarity(text_a: str, text_b: str) -> float:
    """
    Compute cosine similarity between two text blobs using TF-IDF vectors.
    Returns 0.0 if either text is empty or the vectorizer can't build a
    vocabulary (e.g. both texts are just stopwords).
    """
    if not text_a.strip() or not text_b.strip():
        return 0.0

    try:
        vectorizer = TfidfVectorizer(stop_words="english")
        tfidf_matrix = vectorizer.fit_transform([text_a, text_b])
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        return float(round(similarity, 4))
    except ValueError:
        # Raised when the vocabulary is empty after stopword removal
        return 0.0


def _semantic_similarity(text_a: str, text_b: str) -> Optional[float]:
    """Optional sentence-transformer cosine similarity; None if unavailable."""
    model = get_embedding_model()
    if model is None or not text_a.strip() or not text_b.strip():
        return None

    try:
        import numpy as np
        embeddings = model.encode([text_a, text_b])
        denom = (np.linalg.norm(embeddings[0]) * np.linalg.norm(embeddings[1]))
        if denom == 0:
            return None
        sim = float(np.dot(embeddings[0], embeddings[1]) / denom)
        return round(sim, 4)
    except Exception as e:
        logger.warning(f"Semantic similarity computation failed, skipping: {e}")
        return None


def match_resume_to_job(resume_data: Dict[str, Any], job_description: str) -> JobMatchResponse:
    """
    Compare structured resume_data against a raw job_description and return
    a match report: overall match_percentage, matched/missing keywords
    (skills), and actionable suggestions.
    """
    resume_text = _resume_text_blob(resume_data)
    resume_skills = set(resume_data.get("skills") or [])

    # Keyword-level matching: which taxonomy skills does the JD mention,
    # and which of those does the resume actually have?
    jd_skills = set(_extract_skills_from_text(job_description))
    matched_keywords = sorted(jd_skills & resume_skills)
    missing_keywords = sorted(jd_skills - resume_skills)

    keyword_coverage = (
        len(matched_keywords) / len(jd_skills) if jd_skills else None
    )

    tfidf_sim = _tfidf_cosine_similarity(resume_text, job_description)
    semantic_sim = _semantic_similarity(resume_text, job_description)

    # Blend: if the JD mentions taxonomy skills at all, weight keyword
    # coverage heavily (it's the more legible, actionable signal); otherwise
    # fall back to TF-IDF alone.
    if keyword_coverage is not None:
        blended = (0.65 * keyword_coverage) + (0.35 * tfidf_sim)
    else:
        blended = tfidf_sim

    match_percentage = round(min(1.0, blended) * 100, 1)

    suggestions = _generate_suggestions(missing_keywords, match_percentage)

    return JobMatchResponse(
        match_percentage=match_percentage,
        matched_keywords=matched_keywords,
        missing_keywords=missing_keywords,
        suggestions=suggestions,
        tfidf_similarity=round(tfidf_sim, 4),
        semantic_similarity=semantic_sim,
    )


def _generate_suggestions(missing_keywords: List[str], match_percentage: float) -> List[str]:
    suggestions = []

    if missing_keywords:
        top_missing = missing_keywords[:5]
        suggestions.append(
            f"Consider adding or highlighting these skills if you have them: {', '.join(top_missing)}."
        )

    if match_percentage < 40:
        suggestions.append(
            "Your resume's overlap with this job description is low -- consider whether this role "
            "matches your current background, or substantially tailor your resume's skills and "
            "project descriptions toward the JD's language."
        )
    elif match_percentage < 70:
        suggestions.append(
            "You have a reasonable overlap with this role. Tailor your project descriptions to use "
            "terminology from the job description where it genuinely applies."
        )
    else:
        suggestions.append("Strong alignment with this job description. Make sure your most relevant skills appear near the top of your resume.")

    if not missing_keywords and match_percentage >= 70:
        suggestions.append("No major keyword gaps detected for the skills this JD explicitly names.")

    return suggestions
