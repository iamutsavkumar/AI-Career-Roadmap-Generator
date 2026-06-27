"""
AI Resume Scoring System (Phase 11).

Scores a parsed resume across six weighted dimensions and produces an
explainable breakdown (not a black-box single number). Each sub-score has
a concrete, inspectable rule behind it, so the "explainable" requirement
in the spec is satisfied by construction rather than bolted on afterward.

Dimensions and their weights (sum to 1.0):
    Skills           0.30  -- breadth of skills, and fit to target_role if given
    Projects         0.25  -- number of projects + how well-described they are
    Education        0.15  -- presence and completeness of education entries
    Certifications   0.10  -- presence of certifications
    Completeness     0.10  -- are core resume fields (name/email/phone) present
    Quality          0.10  -- resume text quality heuristics (length, structure)

overall_score is the weighted sum of all six sub-scores, rounded to 1 decimal.
"""

import logging
from typing import List, Optional, Tuple
from app.models.resume import Resume
from app.schemas.resume_score_schemas import ResumeScoreResponse, ScoreBreakdownItem
from app.services.skill_gap_service import analyze_skill_gap
from app.services.career_role_service import RoleNotFoundError

logger = logging.getLogger(__name__)

WEIGHTS = {
    "skills": 0.30,
    "projects": 0.25,
    "education": 0.15,
    "certifications": 0.10,
    "completeness": 0.10,
    "quality": 0.10,
}

# Reasonable target counts used as scoring ceilings (hitting or exceeding
# these caps the sub-score at 100; partial counts scale linearly).
TARGET_PROJECT_COUNT = 3
TARGET_CERTIFICATION_COUNT = 2
TARGET_SKILL_COUNT_NO_ROLE = 10  # breadth heuristic when no target_role given


def _score_skills(resume: Resume, target_role: Optional[str]) -> Tuple[float, str]:
    skills = resume.skills or []

    if target_role:
        try:
            gap_result = analyze_skill_gap(skills, target_role)
            score = gap_result.skill_match_percentage
            explanation = (
                f"{len(gap_result.matched_skills)} of {gap_result.total_required_skills} "
                f"skills required for '{target_role}' are present "
                f"({score}% match)."
            )
            return round(score, 1), explanation
        except RoleNotFoundError:
            logger.info(f"Unknown target_role '{target_role}' for scoring; falling back to breadth heuristic.")

    # No target role (or unknown role): score by breadth alone
    score = min(100.0, round((len(skills) / TARGET_SKILL_COUNT_NO_ROLE) * 100, 1))
    explanation = f"{len(skills)} skills listed (no target role given, scored by breadth)."
    return score, explanation


def _score_projects(resume: Resume) -> Tuple[float, str]:
    projects = resume.projects or []
    count = len(projects)

    if count == 0:
        return 0.0, "No projects found on the resume."

    # Count score: reaching TARGET_PROJECT_COUNT projects maxes this part out
    count_score = min(1.0, count / TARGET_PROJECT_COUNT)

    # Quality score: fraction of projects that have both a description and
    # at least one detected technology/skill -- a project with just a title
    # is far less convincing than one with detail.
    well_described = sum(
        1 for p in projects
        if (isinstance(p, dict) and p.get("description") and p.get("technologies"))
    )
    quality_score = well_described / count if count else 0.0

    final = round(((0.6 * count_score) + (0.4 * quality_score)) * 100, 1)
    explanation = (
        f"{count} project(s) found; {well_described} include both a description "
        f"and identifiable technologies."
    )
    return final, explanation


def _score_education(resume: Resume) -> Tuple[float, str]:
    education = resume.education or []
    count = len(education)

    if count == 0:
        return 0.0, "No education entries found on the resume."

    # Completeness of each entry: has institution + degree + at least one year
    complete_entries = sum(
        1 for e in education
        if isinstance(e, dict) and e.get("institution") and e.get("degree") and (e.get("start_year") or e.get("end_year"))
    )
    completeness_ratio = complete_entries / count

    # Having at least one entry is most of the value; completeness refines it
    final = round((0.5 + 0.5 * completeness_ratio) * 100, 1)
    explanation = (
        f"{count} education entry(ies) found; {complete_entries} include institution, "
        f"degree, and a year."
    )
    return final, explanation


def _score_certifications(resume: Resume) -> Tuple[float, str]:
    certifications = resume.certifications or []
    count = len(certifications)

    if count == 0:
        return 0.0, "No certifications found on the resume."

    final = round(min(1.0, count / TARGET_CERTIFICATION_COUNT) * 100, 1)
    explanation = f"{count} certification(s) found."
    return final, explanation


def _score_completeness(resume: Resume) -> Tuple[float, str]:
    """Core contact/identity fields that any well-formed resume should expose."""
    fields = {
        "name": resume.name,
        "email": resume.email,
        "phone": resume.phone,
        "skills": resume.skills,
        "education": resume.education,
    }
    present = sum(1 for v in fields.values() if v)
    total = len(fields)
    final = round((present / total) * 100, 1)

    missing = [k for k, v in fields.items() if not v]
    explanation = (
        "All core fields detected." if not missing
        else f"Missing or undetected: {', '.join(missing)}."
    )
    return final, explanation


def _score_quality(resume: Resume) -> Tuple[float, str]:
    """
    Lightweight text-quality heuristics: resume length (too short suggests
    a sparse resume; very long with little structure is also a smell) and
    whether multiple sections were actually parsed (a proxy for the resume
    being well-organized into recognizable sections).
    """
    text_length = len(resume.raw_text or "")
    sections_present = sum([
        bool(resume.skills),
        bool(resume.education),
        bool(resume.projects),
        bool(resume.certifications),
    ])

    # Length score: anything between ~800 and ~4000 characters is a healthy
    # one-to-two-page resume; shorter is sparse, much longer often means
    # poor editing rather than more substance.
    if text_length < 200:
        length_score = 0.2
    elif text_length < 800:
        length_score = 0.6
    elif text_length <= 4000:
        length_score = 1.0
    else:
        length_score = 0.7

    structure_score = sections_present / 4.0

    final = round(((0.5 * length_score) + (0.5 * structure_score)) * 100, 1)
    explanation = (
        f"Resume text is {text_length} characters long and contains "
        f"{sections_present}/4 recognizable sections (skills, education, projects, certifications)."
    )
    return final, explanation


def score_resume(resume: Resume, target_role: Optional[str] = None) -> ResumeScoreResponse:
    """
    Compute an explainable, weighted score for a parsed resume.
    """
    skills_score, skills_expl = _score_skills(resume, target_role)
    projects_score, projects_expl = _score_projects(resume)
    education_score, education_expl = _score_education(resume)
    cert_score, cert_expl = _score_certifications(resume)
    completeness_score, completeness_expl = _score_completeness(resume)
    quality_score, quality_expl = _score_quality(resume)

    breakdown = [
        ScoreBreakdownItem(label="Skills", score=skills_score, weight=WEIGHTS["skills"], explanation=skills_expl),
        ScoreBreakdownItem(label="Projects", score=projects_score, weight=WEIGHTS["projects"], explanation=projects_expl),
        ScoreBreakdownItem(label="Education", score=education_score, weight=WEIGHTS["education"], explanation=education_expl),
        ScoreBreakdownItem(label="Certifications", score=cert_score, weight=WEIGHTS["certifications"], explanation=cert_expl),
        ScoreBreakdownItem(label="Completeness", score=completeness_score, weight=WEIGHTS["completeness"], explanation=completeness_expl),
        ScoreBreakdownItem(label="Quality", score=quality_score, weight=WEIGHTS["quality"], explanation=quality_expl),
    ]

    overall = round(sum(item.score * item.weight for item in breakdown), 1)

    strengths = [item.label for item in breakdown if item.score >= 75]
    weaknesses = [item.label for item in breakdown if item.score < 50]

    recommendations = _generate_recommendations(breakdown, target_role)

    return ResumeScoreResponse(
        resume_id=resume.id,
        overall_score=overall,
        skills_score=skills_score,
        projects_score=projects_score,
        education_score=education_score,
        certification_score=cert_score,
        completeness_score=completeness_score,
        quality_score=quality_score,
        breakdown=breakdown,
        strengths=strengths,
        weaknesses=weaknesses,
        recommendations=recommendations,
    )


def _generate_recommendations(breakdown: List[ScoreBreakdownItem], target_role: Optional[str]) -> List[str]:
    """Generate plain-language, actionable suggestions from low-scoring dimensions."""
    recs = []
    by_label = {item.label: item for item in breakdown}

    if by_label["Skills"].score < 60:
        if target_role:
            recs.append(f"Add more skills relevant to '{target_role}' — see the missing_skills from skill-gap analysis.")
        else:
            recs.append("List more of your technical skills; aim for at least 8–10 relevant ones.")

    if by_label["Projects"].score < 60:
        recs.append("Add 2–3 projects with a clear description and the technologies used in each.")

    if by_label["Education"].score < 60:
        recs.append("Include your institution, degree, and graduation year for each education entry.")

    if by_label["Certifications"].score < 50:
        recs.append("Consider adding relevant certifications to strengthen your credibility for the role.")

    if by_label["Completeness"].score < 80:
        recs.append("Make sure your name, email, and phone number are clearly visible near the top of the resume.")

    if by_label["Quality"].score < 60:
        recs.append("Organize your resume into clear sections (Skills, Education, Projects, Certifications) and aim for one well-structured page.")

    if not recs:
        recs.append("Your resume is in strong shape — focus next on tailoring it further for specific job descriptions.")

    return recs
