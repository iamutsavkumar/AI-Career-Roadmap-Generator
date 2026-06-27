"""
Skill Gap Analysis Engine (Phase 5).

Compares a user's current skills against a target role's required skills
using a three-tier matching strategy, applied in order of confidence:

1. Exact match       — case-insensitive string equality
2. Alias match        — known synonyms/abbreviations (e.g. "ML" -> "Machine Learning"),
                         reusing the taxonomy built in Part 1
3. Fuzzy match        — RapidFuzz string similarity (catches typos, partial
                         names, e.g. "PyTorch" ~ "Torch")
4. Semantic match      — OPTIONAL sentence-transformer cosine similarity,
                         used only if the library is installed; catches
                         conceptually related but lexically different terms

Each required skill is matched at most once, using the highest-confidence
method that succeeds for it.
"""

import logging
from typing import List, Tuple, Optional

from rapidfuzz import fuzz

from app.utils.skills_taxonomy import ALIAS_LOOKUP
from app.utils.embedding_loader import get_embedding_model, is_semantic_matching_available
from app.services.career_role_service import get_role_required_skills
from app.schemas.skill_gap_schemas import SkillGapResponse, MatchedSkill

logger = logging.getLogger(__name__)

# Tuning thresholds
FUZZY_MATCH_THRESHOLD = 80.0       # RapidFuzz score (0-100) to count as a match
SEMANTIC_MATCH_THRESHOLD = 0.62    # cosine similarity (0-1) to count as a match


def _normalize(skill: str) -> str:
    return skill.strip().lower()


def _canonicalize_user_skill(raw_skill: str) -> str:
    """
    Resolve a raw user-entered skill string to its canonical taxonomy name
    if a known alias matches; otherwise return the cleaned original string.
    This lets "ml", "Js", "Pytorch" etc. resolve consistently before comparison.
    """
    normalized = _normalize(raw_skill)
    return ALIAS_LOOKUP.get(normalized, raw_skill.strip())


def _try_exact_match(required_skill: str, user_skills_canonical: List[Tuple[str, str]]) -> Optional[MatchedSkill]:
    """user_skills_canonical: list of (original_input, canonicalized_form)."""
    target_norm = _normalize(required_skill)
    for original, canonical in user_skills_canonical:
        if _normalize(canonical) == target_norm or _normalize(original) == target_norm:
            return MatchedSkill(
                skill=required_skill,
                matched_user_input=original,
                match_type="exact" if _normalize(original) == target_norm else "alias",
                confidence=1.0,
            )
    return None


def _try_fuzzy_match(required_skill: str, user_skills_canonical: List[Tuple[str, str]]) -> Optional[MatchedSkill]:
    """
    RapidFuzz-based fuzzy matching, used to catch typos and close variants
    (e.g. "PyTorch" vs "Pytorch", "Tensorflow" vs "TensorFlow").

    Short strings (<=3 chars) are excluded from fuzzy matching: RapidFuzz's
    WRatio uses partial-ratio scoring for length-mismatched pairs, which
    causes abbreviations like "JS" to score a false-positive high similarity
    against unrelated longer strings that merely contain "js" as a substring
    (e.g. "Vue.js"). Short forms are handled by the alias table instead.
    """
    best_score = 0.0
    best_original = None

    if len(required_skill.strip()) <= 3:
        return None  # required skill itself is too short for safe fuzzy comparison

    for original, canonical in user_skills_canonical:
        if len(original.strip()) <= 3 or len(canonical.strip()) <= 3:
            continue

        # Use ratio + token_sort_ratio (not WRatio) to avoid partial-ratio
        # short-string false positives; take the stricter (minimum) of the two
        # so a match must be consistent under both comparisons.
        score_raw = min(fuzz.ratio(required_skill.lower(), original.lower()),
                         fuzz.token_sort_ratio(required_skill.lower(), original.lower()))
        score_canonical = min(fuzz.ratio(required_skill.lower(), canonical.lower()),
                               fuzz.token_sort_ratio(required_skill.lower(), canonical.lower()))
        score = max(score_raw, score_canonical)

        if score > best_score:
            best_score = score
            best_original = original

    if best_original is not None and best_score >= FUZZY_MATCH_THRESHOLD:
        return MatchedSkill(
            skill=required_skill,
            matched_user_input=best_original,
            match_type="fuzzy",
            confidence=round(best_score / 100.0, 2),
        )
    return None


def _try_semantic_match(required_skill: str, user_skills_canonical: List[Tuple[str, str]]) -> Optional[MatchedSkill]:
    """
    Optional semantic similarity pass using sentence-transformers embeddings.
    Silently returns None if the library/model isn't available, so callers
    don't need to special-case its absence.
    """
    model = get_embedding_model()
    if model is None or not user_skills_canonical:
        return None

    try:
        import numpy as np  # local import: only needed on this optional path

        user_texts = [original for original, _ in user_skills_canonical]
        target_embedding = model.encode([required_skill])[0]
        user_embeddings = model.encode(user_texts)

        # Cosine similarity
        def cosine_sim(a, b):
            denom = (np.linalg.norm(a) * np.linalg.norm(b))
            return float(np.dot(a, b) / denom) if denom else 0.0

        scores = [cosine_sim(target_embedding, emb) for emb in user_embeddings]
        best_idx = int(np.argmax(scores)) if scores else -1

        if best_idx >= 0 and scores[best_idx] >= SEMANTIC_MATCH_THRESHOLD:
            return MatchedSkill(
                skill=required_skill,
                matched_user_input=user_texts[best_idx],
                match_type="semantic",
                confidence=round(scores[best_idx], 2),
            )
    except Exception as e:
        logger.warning(f"Semantic matching failed, skipping: {e}")

    return None


def analyze_skill_gap(user_skills: List[str], target_role: str) -> SkillGapResponse:
    """
    Run the full multi-tier matching pipeline and produce a skill gap report
    comparing the user's skills against the target role's requirements.
    """
    required_skills = get_role_required_skills(target_role)

    # Pre-canonicalize all user skills once
    user_skills_canonical = [(s, _canonicalize_user_skill(s)) for s in user_skills if s.strip()]

    matched_details: List[MatchedSkill] = []
    missing_skills: List[str] = []

    for required_skill in required_skills:
        match = (
            _try_exact_match(required_skill, user_skills_canonical)
            or _try_fuzzy_match(required_skill, user_skills_canonical)
            or _try_semantic_match(required_skill, user_skills_canonical)
        )

        if match:
            matched_details.append(match)
        else:
            missing_skills.append(required_skill)

    matched_skills = [m.skill for m in matched_details]
    total_required = len(required_skills)
    match_percentage = round((len(matched_skills) / total_required) * 100, 1) if total_required else 0.0

    return SkillGapResponse(
        target_role=target_role,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        skill_match_percentage=match_percentage,
        match_details=matched_details,
        total_required_skills=total_required,
    )
