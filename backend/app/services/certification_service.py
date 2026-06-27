"""
Certification Recommendation Engine (Phase 8).

Recommends certifications for a target role, ranked by relevance to the
user's actual skill gap (not just role association). A certification that
covers several of the user's missing skills ranks higher than one whose
skills the user has already covered, and certifications are tie-broken
by level appropriateness: if the user is missing most of the role's core
skills (early in their journey), beginner/intermediate certs are favored;
once most skills are already matched, advanced certs are favored.
"""

import json
import logging
import os
from functools import lru_cache
from typing import Dict, List

from app.services.career_role_service import get_role
from app.services.skill_gap_service import analyze_skill_gap
from app.schemas.certification_schemas import (
    CertificationRecommendationResponse,
    RecommendedCertification,
)
from app.utils.exceptions import AppException

logger = logging.getLogger(__name__)

_DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "certifications.json")

LEVEL_RANK = {"Beginner": 0, "Intermediate": 1, "Advanced": 2}


@lru_cache(maxsize=1)
def _load_certification_data() -> Dict[str, dict]:
    try:
        with open(_DATA_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        logger.info(f"Loaded {len(data)} certifications from {_DATA_PATH}")
        return data
    except FileNotFoundError:
        logger.error(f"Certification data file not found at {_DATA_PATH}")
        raise AppException("Certification database file is missing.", status_code=500)
    except json.JSONDecodeError as e:
        logger.error(f"Certification data file is malformed: {e}")
        raise AppException("Certification database file is malformed.", status_code=500)


def recommend_certifications(
    target_role: str,
    user_skills: List[str] = None,
    max_certifications: int = 10,
) -> CertificationRecommendationResponse:
    """
    Return certifications associated with target_role, ranked by how many
    of the user's currently-missing skills each certification addresses.
    """
    user_skills = user_skills or []
    role = get_role(target_role)
    cert_catalog = _load_certification_data()

    # Determine which of the role's skills the user is missing, to weight relevance.
    if user_skills:
        gap_result = analyze_skill_gap(user_skills, target_role)
        missing_skills = set(gap_result.missing_skills)
        overall_gap_ratio = len(missing_skills) / max(gap_result.total_required_skills, 1)
    else:
        # No skills provided: treat everything as missing (full beginner journey)
        missing_skills = set(role.skills + role.tools)
        overall_gap_ratio = 1.0

    candidates: List[RecommendedCertification] = []

    for cert_name in role.certifications:
        meta = cert_catalog.get(cert_name)
        if not meta:
            logger.warning(f"Certification '{cert_name}' referenced by role but missing metadata; skipping.")
            continue

        relevant_skills = meta.get("relevant_skills", [])
        overlap_with_missing = [s for s in relevant_skills if s in missing_skills]

        # Base relevance: fraction of this cert's relevant skills that are
        # actually still missing for the user (more overlap = more useful now).
        base_relevance = (
            len(overlap_with_missing) / len(relevant_skills) if relevant_skills else 0.5
        )

        # Level-fit bonus: if the user has a large overall gap (early-stage),
        # favor beginner/intermediate certs; if gap is small (advanced-stage),
        # favor advanced certs. This nudges ranking without overriding skill overlap.
        cert_level_rank = LEVEL_RANK.get(meta.get("level", "Intermediate"), 1)
        target_level_rank = 0 if overall_gap_ratio > 0.66 else (2 if overall_gap_ratio < 0.33 else 1)
        level_fit = 1.0 - (abs(cert_level_rank - target_level_rank) / 2.0)

        relevance_score = round((0.75 * base_relevance) + (0.25 * level_fit), 2)

        candidates.append(RecommendedCertification(
            name=cert_name,
            provider=meta.get("provider", "Unknown"),
            url=meta.get("url", ""),
            level=meta.get("level", "Intermediate"),
            relevant_skills=relevant_skills,
            relevance_score=relevance_score,
        ))

    # Rank highest relevance first; stable sort preserves role-database order on ties
    candidates.sort(key=lambda c: c.relevance_score, reverse=True)

    return CertificationRecommendationResponse(
        target_role=target_role,
        recommended_certifications=candidates[:max_certifications],
    )
