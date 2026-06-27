"""
Timeline Prediction Service (Phase 9).

Estimates how long it will take a user to close their skill gap for a
target role, given how many hours per week they can dedicate to learning,
and produces a week-by-week study plan.

Algorithm:
1. Reuse the Roadmap Generator's per-skill base time estimates (Phase 6),
   which assume a reference pace of REFERENCE_HOURS_PER_WEEK hours/week.
2. Convert each skill's base-weeks estimate into total study HOURS
   (weeks * reference hours/week) — this gives an effort estimate that is
   independent of any particular weekly pace.
3. Divide total hours by the user's actual hours_per_week to get the
   real-world number of weeks required.
4. Walk the missing skills in Beginner -> Intermediate -> Advanced order,
   allocating the user's weekly hour budget across skills to build a
   concrete week-by-week plan (a skill can span multiple weeks if it
   needs more hours than fit in one week).
"""

import math
from typing import List, Dict
from app.services.roadmap_service import generate_roadmap, BASE_WEEKS_PER_SKILL
from app.utils.skill_levels import LEVEL_ORDER
from app.schemas.timeline_schemas import TimelinePredictionResponse, WeeklyPlanEntry

# The BASE_WEEKS_PER_SKILL constants in roadmap_service assume this reference
# study pace. Keeping it explicit here makes the hours<->weeks conversion
# transparent and easy to recalibrate.
REFERENCE_HOURS_PER_WEEK = 10.0


def _skill_hours(level: str) -> float:
    """Total study hours a skill at a given level requires, at the reference pace."""
    return BASE_WEEKS_PER_SKILL[level] * REFERENCE_HOURS_PER_WEEK


def predict_timeline(
    user_skills: List[str],
    target_role: str,
    hours_per_week: float,
) -> TimelinePredictionResponse:
    """
    Predict the time required to close the skill gap for target_role,
    given the user's available hours_per_week, and produce a weekly plan.
    """
    roadmap = generate_roadmap(user_skills, target_role)

    level_map = {
        "Beginner": roadmap.beginner.skills,
        "Intermediate": roadmap.intermediate.skills,
        "Advanced": roadmap.advanced.skills,
    }

    # Build an ordered list of (skill, level, hours_required) across all levels
    skill_queue: List[Dict] = []
    for level in LEVEL_ORDER:
        for skill in level_map[level]:
            skill_queue.append({
                "skill": skill,
                "level": level,
                "hours_remaining": _skill_hours(level),
            })

    total_hours = sum(item["hours_remaining"] for item in skill_queue)
    estimated_weeks = math.ceil(total_hours / hours_per_week) if total_hours > 0 else 0
    estimated_months = round(estimated_weeks / 4.345, 1)  # average weeks per month

    # Build the week-by-week plan by greedily filling each week's hour
    # budget with whichever skill(s) are next in the queue.
    weekly_plan: List[WeeklyPlanEntry] = []
    week_number = 0
    queue_idx = 0

    while queue_idx < len(skill_queue):
        week_number += 1
        hours_left_this_week = hours_per_week
        focus_skills_this_week: List[str] = []
        levels_this_week = set()

        while queue_idx < len(skill_queue) and hours_left_this_week > 0:
            current = skill_queue[queue_idx]
            hours_to_spend = min(current["hours_remaining"], hours_left_this_week)

            if hours_to_spend > 0:
                if current["skill"] not in focus_skills_this_week:
                    focus_skills_this_week.append(current["skill"])
                levels_this_week.add(current["level"])
                current["hours_remaining"] -= hours_to_spend
                hours_left_this_week -= hours_to_spend

            if current["hours_remaining"] <= 0.001:
                queue_idx += 1  # move to next skill
            else:
                break  # this week's hours are exhausted mid-skill

        # Label the week by its most advanced level in progress that week
        week_level = "Advanced" if "Advanced" in levels_this_week else (
            "Intermediate" if "Intermediate" in levels_this_week else "Beginner"
        )

        weekly_plan.append(WeeklyPlanEntry(
            week=week_number,
            level=week_level,
            focus_skills=focus_skills_this_week,
            hours_allocated=round(hours_per_week - hours_left_this_week, 1),
        ))

        # Safety valve: avoid runaway loops on pathological input (e.g. extremely
        # low hours_per_week relative to total_hours producing thousands of weeks)
        if week_number > 520:  # 10 years cap
            break

    return TimelinePredictionResponse(
        target_role=target_role,
        hours_per_week=hours_per_week,
        total_estimated_hours=round(total_hours, 1),
        estimated_weeks=estimated_weeks,
        estimated_months=estimated_months,
        weekly_plan=weekly_plan,
    )
