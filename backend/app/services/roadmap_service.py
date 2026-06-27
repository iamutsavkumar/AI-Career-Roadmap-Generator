"""
Learning Roadmap Generator (Phase 6).

Takes the missing skills from the Skill Gap Analysis Engine and groups
them into Beginner / Intermediate / Advanced learning levels using the
skill-level taxonomy, producing a progressive study plan.

Time estimates per skill are intentionally simple and transparent (rather
than a black-box model) so they're easy to reason about and tune:
- Beginner skills: ~1.5 weeks each to reach working competency
- Intermediate skills: ~2.5 weeks each
- Advanced skills: ~4 weeks each

These per-skill base estimates are also reused by the Timeline Prediction
service (Phase 9) to stay consistent across the two features.
"""

from typing import List, Dict
from app.utils.skill_levels import get_skill_level, LEVEL_ORDER
from app.services.skill_gap_service import analyze_skill_gap
from app.schemas.roadmap_schemas import RoadmapResponse, RoadmapLevel

# Base weeks-to-competency per level, assuming a standard study pace.
# (Phase 9 timeline prediction adjusts these by the user's actual hours/week.)
BASE_WEEKS_PER_SKILL: Dict[str, float] = {
    "Beginner": 1.5,
    "Intermediate": 2.5,
    "Advanced": 4.0,
}


def bucket_skills_by_level(skills: List[str]) -> Dict[str, List[str]]:
    """Group a flat list of skills into level buckets, preserving input order within each bucket."""
    buckets: Dict[str, List[str]] = {level: [] for level in LEVEL_ORDER}
    for skill in skills:
        level = get_skill_level(skill)
        buckets[level].append(skill)
    return buckets


def generate_roadmap(user_skills: List[str], target_role: str) -> RoadmapResponse:
    """
    Generate a leveled learning roadmap for the missing skills between
    a user's current skills and a target role's requirements.
    """
    gap_result = analyze_skill_gap(user_skills, target_role)
    missing_skills = gap_result.missing_skills

    buckets = bucket_skills_by_level(missing_skills)

    levels = {}
    total_weeks = 0
    for level_name in LEVEL_ORDER:
        skills_in_level = buckets[level_name]
        weeks = round(len(skills_in_level) * BASE_WEEKS_PER_SKILL[level_name])
        total_weeks += weeks
        levels[level_name.lower()] = RoadmapLevel(
            level=level_name,
            skills=skills_in_level,
            estimated_weeks=weeks,
        )

    return RoadmapResponse(
        target_role=target_role,
        beginner=levels["beginner"],
        intermediate=levels["intermediate"],
        advanced=levels["advanced"],
        total_estimated_weeks=total_weeks,
    )
