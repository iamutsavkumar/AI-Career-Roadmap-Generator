"""
Project Recommendation Engine (Phase 7).

For each missing skill identified by the Skill Gap Analysis Engine, looks up
a curated set of hands-on projects from app/data/project_recommendations.json
that would help the user gain that skill, then returns a deduplicated,
capped list ordered by how foundational the missing skill is (skills that
appear earlier in the role's required-skills list are prioritized, since
the role database itself encodes skills roughly in order of importance).
"""

import json
import logging
import os
from functools import lru_cache
from typing import Dict, List

from app.services.skill_gap_service import analyze_skill_gap
from app.services.career_role_service import get_role
from app.schemas.project_schemas import ProjectRecommendationResponse, RecommendedProject
from app.utils.exceptions import AppException

logger = logging.getLogger(__name__)

_DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "project_recommendations.json")


@lru_cache(maxsize=1)
def _load_project_data() -> Dict[str, list]:
    try:
        with open(_DATA_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        logger.info(f"Loaded project recommendations for {len(data)} skills from {_DATA_PATH}")
        return data
    except FileNotFoundError:
        logger.error(f"Project recommendation data file not found at {_DATA_PATH}")
        raise AppException("Project recommendation database file is missing.", status_code=500)
    except json.JSONDecodeError as e:
        logger.error(f"Project recommendation data file is malformed: {e}")
        raise AppException("Project recommendation database file is malformed.", status_code=500)


def get_projects_for_skill(skill: str) -> List[dict]:
    """Return the raw project dicts associated with a given skill, or an empty list."""
    return _load_project_data().get(skill, [])


def recommend_projects(
    user_skills: List[str],
    target_role: str,
    max_projects: int = 6,
) -> ProjectRecommendationResponse:
    """
    Recommend hands-on projects targeting the user's missing skills for a role.

    Strategy: walk the role's required skills in their original (importance)
    order, and for each missing one, pull its top project(s) from the
    catalog. This naturally prioritizes core skills over peripheral ones
    while still covering breadth across the gap. Projects are deduplicated
    by title across multiple missing skills, and capped at max_projects.
    """
    gap_result = analyze_skill_gap(user_skills, target_role)
    missing_skills = gap_result.missing_skills

    # Preserve the role's original skill ordering for missing skills,
    # so foundational skills get project priority over peripheral ones.
    role = get_role(target_role)
    ordered_skill_universe = list(dict.fromkeys(role.skills + role.tools))
    ordered_missing = [s for s in ordered_skill_universe if s in missing_skills]

    recommended: List[RecommendedProject] = []
    seen_titles = set()

    for skill in ordered_missing:
        if len(recommended) >= max_projects:
            break

        catalog_entries = get_projects_for_skill(skill)
        for entry in catalog_entries:
            if len(recommended) >= max_projects:
                break
            if entry["title"] in seen_titles:
                continue
            seen_titles.add(entry["title"])
            recommended.append(RecommendedProject(
                title=entry["title"],
                difficulty=entry["difficulty"],
                skills_gained=entry["skills_gained"],
                estimated_weeks=entry["estimated_weeks"],
                addresses_missing_skill=skill,
            ))

    return ProjectRecommendationResponse(
        target_role=target_role,
        missing_skills_considered=missing_skills,
        recommended_projects=recommended,
    )
