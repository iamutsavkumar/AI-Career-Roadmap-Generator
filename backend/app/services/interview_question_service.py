"""
Interview Question Generator (Phase 13).

Generates four categories of interview questions personalized to the
target role, the user's skills/skill-gaps, and (optionally) their resume's
specific projects:

- Technical:  pulled from a per-skill question bank, prioritizing the
              role's core required skills (and weighted toward skills the
              user is missing, since those are likely probed in interviews
              to test depth despite gaps).
- Behavioral: generic, role-agnostic behavioral bank (STAR-style prompts).
- Project:    generated dynamically from the resume's actual listed
              projects, if resume_data is provided; falls back to generic
              project questions otherwise.
- HR:         generic HR/screening question bank.

Each question carries a difficulty label, and the optional `difficulty`
filter on the request restricts results to that single level.
"""

import json
import logging
import os
import random
from functools import lru_cache
from typing import Dict, List, Any, Optional

from app.services.career_role_service import get_role
from app.schemas.interview_schemas import InterviewQuestionResponse, InterviewQuestion
from app.utils.exceptions import AppException

logger = logging.getLogger(__name__)

_DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "interview_questions.json")

MAX_TECHNICAL_QUESTIONS = 8
MAX_BEHAVIORAL_QUESTIONS = 5
MAX_PROJECT_QUESTIONS = 5
MAX_HR_QUESTIONS = 5

VALID_DIFFICULTIES = ("Beginner", "Intermediate", "Advanced")


@lru_cache(maxsize=1)
def _load_question_bank() -> Dict[str, Any]:
    with open(_DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def _normalize_difficulty(difficulty: Optional[str]) -> Optional[str]:
    if not difficulty:
        return None
    normalized = difficulty.strip().capitalize()
    if normalized not in VALID_DIFFICULTIES:
        raise AppException(
            f"Invalid difficulty '{difficulty}'. Must be one of: {', '.join(VALID_DIFFICULTIES)}.",
            status_code=422,
        )
    return normalized


def _filter_by_difficulty(questions: List[InterviewQuestion], difficulty: Optional[str]) -> List[InterviewQuestion]:
    if not difficulty:
        return questions
    return [q for q in questions if q.difficulty == difficulty]


def _generate_technical_questions(target_role: str, user_skills: List[str], difficulty: Optional[str]) -> List[InterviewQuestion]:
    bank = _load_question_bank()
    role = get_role(target_role)
    role_skills = list(dict.fromkeys(role.skills + role.tools))

    user_skills_lower = {s.lower() for s in user_skills}

    questions: List[InterviewQuestion] = []
    seen_question_text = set()

    # Prioritize role skills the user does NOT have (interviewers probe gaps
    # to gauge depth/awareness), then fill in with skills the user does have.
    missing_first = sorted(role_skills, key=lambda s: s.lower() in user_skills_lower)

    for skill in missing_first:
        skill_questions = bank["technical_by_skill"].get(skill, [])
        for q in skill_questions:
            if q["question"] in seen_question_text:
                continue
            seen_question_text.add(q["question"])
            questions.append(InterviewQuestion(question=q["question"], difficulty=q["difficulty"], topic=skill))

    # Top up with generic technical questions if we're short
    for q in bank["generic_technical"]:
        if len(questions) >= MAX_TECHNICAL_QUESTIONS * 2:
            break
        if q["question"] in seen_question_text:
            continue
        seen_question_text.add(q["question"])
        questions.append(InterviewQuestion(question=q["question"], difficulty=q["difficulty"], topic=None))

    questions = _filter_by_difficulty(questions, difficulty)
    return questions[:MAX_TECHNICAL_QUESTIONS]


def _generate_behavioral_questions(difficulty: Optional[str]) -> List[InterviewQuestion]:
    bank = _load_question_bank()
    questions = [
        InterviewQuestion(question=q["question"], difficulty=q["difficulty"], topic="Behavioral")
        for q in bank["behavioral"]
    ]
    random.shuffle(questions)
    questions = _filter_by_difficulty(questions, difficulty)
    return questions[:MAX_BEHAVIORAL_QUESTIONS]


def _generate_project_questions(resume_data: Optional[Dict[str, Any]], difficulty: Optional[str]) -> List[InterviewQuestion]:
    questions: List[InterviewQuestion] = []

    projects = (resume_data or {}).get("projects") or []
    for project in projects:
        if not isinstance(project, dict):
            continue
        title = project.get("title")
        if not title:
            continue

        technologies = project.get("technologies") or []
        tech_str = f" (you used {', '.join(technologies)})" if technologies else ""

        questions.append(InterviewQuestion(
            question=f"Walk me through your '{title}' project{tech_str}. What was the hardest technical decision you made while building it?",
            difficulty="Intermediate",
            topic=title,
        ))
        questions.append(InterviewQuestion(
            question=f"If you had to scale '{title}' to handle 100x more data/users, what would you change about the design?",
            difficulty="Advanced",
            topic=title,
        ))

    if not questions:
        # Fallback generic project questions when no resume_data/projects given
        questions = [
            InterviewQuestion(
                question="Tell me about the most challenging project you've worked on and your specific contribution to it.",
                difficulty="Intermediate",
                topic=None,
            ),
            InterviewQuestion(
                question="Describe a project that didn't go as planned. What would you do differently?",
                difficulty="Intermediate",
                topic=None,
            ),
        ]

    questions = _filter_by_difficulty(questions, difficulty)
    return questions[:MAX_PROJECT_QUESTIONS]


def _generate_hr_questions(difficulty: Optional[str]) -> List[InterviewQuestion]:
    bank = _load_question_bank()
    questions = [
        InterviewQuestion(question=q["question"], difficulty=q["difficulty"], topic="HR")
        for q in bank["hr"]
    ]
    questions = _filter_by_difficulty(questions, difficulty)
    return questions[:MAX_HR_QUESTIONS]


def generate_interview_questions(
    target_role: str,
    user_skills: List[str] = None,
    resume_data: Optional[Dict[str, Any]] = None,
    difficulty: Optional[str] = None,
) -> InterviewQuestionResponse:
    """
    Generate a full set of personalized interview questions for target_role.
    """
    user_skills = user_skills or []
    difficulty = _normalize_difficulty(difficulty)

    technical = _generate_technical_questions(target_role, user_skills, difficulty)
    behavioral = _generate_behavioral_questions(difficulty)
    project = _generate_project_questions(resume_data, difficulty)
    hr = _generate_hr_questions(difficulty)

    return InterviewQuestionResponse(
        target_role=target_role,
        technical=technical,
        behavioral=behavioral,
        project=project,
        hr=hr,
    )
