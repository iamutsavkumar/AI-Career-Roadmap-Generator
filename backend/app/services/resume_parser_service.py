"""
Resume Parser Service.

Extracts structured fields (name, email, phone, skills, education,
projects, certifications) from raw resume text using a combination of:
- Regex pattern matching (email, phone, section headers, year ranges)
- spaCy NER (person name, org names as fallback signals)
- Keyword/alias matching against a known skills taxonomy

Each extraction function is independently reusable and testable.
"""

import re
import logging
from typing import List, Dict, Optional

from app.utils.nlp_loader import get_nlp
from app.utils.skills_taxonomy import ALIAS_LOOKUP, ALL_CANONICAL_SKILLS
from app.utils.exceptions import ParsingError

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Regex patterns
# ---------------------------------------------------------------------------

EMAIL_PATTERN = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")

# Matches common phone formats: +91 98765 43210, (123) 456-7890, 123-456-7890, etc.
PHONE_PATTERN = re.compile(
    r"(\+?\d{1,3}[\s.-]?)?(\(?\d{2,4}\)?[\s.-]?)?\d{3}[\s.-]?\d{3,4}(?:[\s.-]?\d{2,4})?"
)

YEAR_RANGE_PATTERN = re.compile(
    r"(19|20)\d{2}\s*(?:-|–|to)\s*((19|20)\d{2}|present|current)", re.IGNORECASE
)
YEAR_PATTERN = re.compile(r"(19|20)\d{2}")

# Section header detection (case-insensitive, line must be short -> likely a header)
SECTION_HEADERS = {
    "education": ["education", "academic background", "academics"],
    "skills": ["skills", "technical skills", "core competencies", "technologies"],
    "projects": ["projects", "personal projects", "academic projects", "key projects"],
    "certifications": ["certifications", "certificates", "licenses & certifications"],
    "experience": ["experience", "work experience", "professional experience", "employment history"],
}

DEGREE_KEYWORDS = [
    "b.tech", "btech", "bachelor", "b.sc", "bsc", "b.e", "be ",
    "m.tech", "mtech", "master", "m.sc", "msc", "mba", "phd", "ph.d",
    "associate degree", "diploma", "高中",
]


# ---------------------------------------------------------------------------
# Section splitting helper
# ---------------------------------------------------------------------------

def _split_into_sections(text: str) -> Dict[str, str]:
    """
    Split resume text into named sections based on detected header lines.
    Returns a dict mapping section_key -> section_text (raw, unparsed).
    Any text before the first detected header is stored under 'header' (name/contact area).
    """
    lines = text.splitlines()
    sections: Dict[str, List[str]] = {"header": []}
    current_section = "header"

    for line in lines:
        stripped = line.strip()
        normalized = stripped.lower().rstrip(":")

        matched_section = None
        if 0 < len(normalized) <= 40:  # headers are short lines
            for section_key, keywords in SECTION_HEADERS.items():
                if normalized in keywords or any(normalized == kw for kw in keywords):
                    matched_section = section_key
                    break
                # also allow header lines like "TECHNICAL SKILLS" with extra words
                if any(kw in normalized and len(normalized) <= len(kw) + 15 for kw in keywords):
                    matched_section = section_key
                    break

        if matched_section:
            current_section = matched_section
            sections.setdefault(current_section, [])
            continue

        sections.setdefault(current_section, []).append(line)

    return {key: "\n".join(value).strip() for key, value in sections.items()}


# ---------------------------------------------------------------------------
# Individual field extractors
# ---------------------------------------------------------------------------

def extract_email(text: str) -> Optional[str]:
    match = EMAIL_PATTERN.search(text)
    return match.group(0) if match else None


def extract_phone(text: str) -> Optional[str]:
    for match in PHONE_PATTERN.finditer(text):
        candidate = match.group(0).strip()
        digit_count = sum(c.isdigit() for c in candidate)
        # Require a realistic phone-length digit count to avoid false positives
        # (e.g. matching a stray 4-digit year or zip code fragment)
        if 7 <= digit_count <= 15:
            return candidate
    return None


def extract_name(text: str, header_section: str) -> Optional[str]:
    """
    Heuristic: the candidate's name is usually one of the first few lines
    of the resume header (above contact details), or the top spaCy PERSON
    entity detected within the header section.
    """
    # Heuristic 1: scan the first few non-empty lines of the header section.
    # Skip lines that are clearly contact info (contain '@' or digits, e.g.
    # phone numbers) rather than aborting after the first line, since name
    # placement relative to phone/email varies across resume templates.
    candidate_lines = [l.strip() for l in header_section.splitlines() if l.strip()][:5]
    for candidate in candidate_lines:
        if "@" in candidate or any(ch.isdigit() for ch in candidate):
            continue
        word_count = len(candidate.split())
        if 1 <= word_count <= 4 and candidate[0].isupper():
            return candidate

    # Heuristic 2: spaCy NER fallback over the header section
    try:
        nlp = get_nlp()
        doc = nlp(header_section[:500])  # limit for performance
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                return ent.text.strip()
    except Exception as e:
        logger.warning(f"spaCy NER name extraction failed: {e}")

    return None


def extract_skills(text: str) -> List[str]:
    """
    Match known skill aliases against the resume text.
    Returns a deduplicated, sorted list of canonical skill names.
    Uses word-boundary regex matching to avoid partial-word false positives.
    """
    text_lower = text.lower()
    found = set()

    for alias, canonical in ALIAS_LOOKUP.items():
        # Escape special regex chars in alias (e.g. "c++", "c#")
        pattern = r"(?<![a-zA-Z0-9+#])" + re.escape(alias) + r"(?![a-zA-Z0-9+#])"
        if re.search(pattern, text_lower):
            found.add(canonical)

    return sorted(found)


def extract_education(education_section: str) -> List[Dict]:
    """
    Parse the education section into structured entries.
    Splits on blank lines / degree keyword boundaries as a heuristic.
    """
    if not education_section:
        return []

    entries = []
    blocks = _split_into_entry_blocks(education_section)

    if not blocks:
        blocks = [education_section]

    for block in blocks:
        lines = [l.strip() for l in block.splitlines() if l.strip()]
        if not lines:
            continue

        block_lower = block.lower()
        degree = None
        for kw in DEGREE_KEYWORDS:
            if kw in block_lower:
                # try to extract the full line containing the degree keyword
                for line in lines:
                    if kw in line.lower():
                        degree = line.strip()
                        break
                break

        # Year extraction: grab all 4-digit years in the block (non-capturing
        # group so findall returns full year strings, not partial groups).
        start_year, end_year = None, None
        all_year_strings = re.findall(r"(?:19|20)\d{2}", block)
        if all_year_strings:
            start_year = all_year_strings[0]
            end_year = all_year_strings[-1] if len(all_year_strings) > 1 else None

        # institution heuristic: first line that isn't the degree line,
        # with trailing year-range text stripped off
        institution = None
        for line in lines:
            if line != degree:
                institution = re.sub(
                    r",?\s*(?:19|20)\d{2}\s*(?:-|–|to)\s*(?:(?:19|20)\d{2}|present|current)\s*$",
                    "",
                    line,
                    flags=re.IGNORECASE,
                ).strip().rstrip(",").strip()
                break

        entries.append({
            "institution": institution,
            "degree": degree,
            "field_of_study": None,
            "start_year": start_year,
            "end_year": end_year,
            "raw_text": block,
        })

    return entries


def _split_into_entry_blocks(section_text: str) -> List[str]:
    r"""
    Split a section's text into entry blocks (one block per project/education
    item/etc). PDF text extraction often collapses blank-line separators into
    plain newlines, so this uses two strategies:

    1. Primary: split on blank lines (`\n\s*\n`) if any exist.
    2. Fallback: if no blank lines are found (single contiguous block),
       use a "new title line" heuristic — a short line (<= 80 chars,
       no terminal sentence punctuation) that is followed by a longer,
       sentence-like line is treated as the start of a new entry.
    """
    if not section_text:
        return []

    blank_line_blocks = [b.strip() for b in re.split(r"\n\s*\n", section_text) if b.strip()]
    if len(blank_line_blocks) > 1:
        return blank_line_blocks

    # Fallback: heuristic title-line detection
    lines = [l.strip() for l in section_text.splitlines() if l.strip()]
    if not lines:
        return []

    blocks: List[List[str]] = []
    current: List[str] = []

    def _looks_like_title(line: str, next_line: Optional[str]) -> bool:
        if len(line) > 80:
            return False
        if line.endswith((".", ",")):
            return False
        # A title line is usually shorter than the description that follows it
        if next_line and len(next_line) > len(line) and len(line.split()) <= 8:
            return True
        return False

    for idx, line in enumerate(lines):
        next_line = lines[idx + 1] if idx + 1 < len(lines) else None
        if current and _looks_like_title(line, next_line):
            blocks.append(current)
            current = [line]
        else:
            current.append(line)

    if current:
        blocks.append(current)

    return ["\n".join(b) for b in blocks]


def extract_projects(projects_section: str) -> List[Dict]:
    """
    Parse the projects section into structured entries.
    Each block is treated as one project. Technologies are detected
    via the skills taxonomy within each block.
    """
    if not projects_section:
        return []

    entries = []
    blocks = _split_into_entry_blocks(projects_section)
    if not blocks:
        blocks = [projects_section]

    for block in blocks:
        lines = [l.strip() for l in block.splitlines() if l.strip()]
        if not lines:
            continue

        title = lines[0].lstrip("-•* ").strip()
        description = " ".join(lines[1:]) if len(lines) > 1 else None
        technologies = extract_skills(block)

        entries.append({
            "title": title,
            "description": description,
            "technologies": technologies,
            "raw_text": block,
        })

    return entries


def extract_certifications(cert_section: str) -> List[Dict]:
    """
    Parse the certifications section into structured entries.
    Each non-empty line is treated as one certification.
    """
    if not cert_section:
        return []

    entries = []
    for line in cert_section.splitlines():
        clean_line = line.strip().lstrip("-•* ").strip()
        if not clean_line:
            continue

        year_match = YEAR_PATTERN.search(clean_line)
        year = year_match.group(0) if year_match else None

        # issuer heuristic: text after a comma, dash, or "by"/"from" keyword
        issuer = None
        issuer_match = re.search(r"(?:,|-|–|\bby\b|\bfrom\b)\s*([A-Za-z][A-Za-z0-9 &.]+)$", clean_line)
        if issuer_match:
            issuer = issuer_match.group(1).strip()

        entries.append({
            "name": clean_line,
            "issuer": issuer,
            "year": year,
            "raw_text": clean_line,
        })

    return entries


# ---------------------------------------------------------------------------
# Master parse function
# ---------------------------------------------------------------------------

def parse_resume_text(raw_text: str) -> Dict:
    """
    Run the full extraction pipeline on raw resume text and return
    a structured dictionary matching the ParsedResumeData schema.
    """
    if not raw_text or not raw_text.strip():
        raise ParsingError("Cannot parse empty resume text.")

    try:
        sections = _split_into_sections(raw_text)

        header_section = sections.get("header", "")
        education_section = sections.get("education", "")
        projects_section = sections.get("projects", "")
        certifications_section = sections.get("certifications", "")

        parsed = {
            "name": extract_name(raw_text, header_section),
            "email": extract_email(raw_text),
            "phone": extract_phone(raw_text),
            "skills": extract_skills(raw_text),  # search whole doc, not just skills section
            "education": extract_education(education_section),
            "projects": extract_projects(projects_section),
            "certifications": extract_certifications(certifications_section),
        }
        return parsed

    except ParsingError:
        raise
    except Exception as e:
        logger.error(f"Unexpected error while parsing resume: {e}")
        raise ParsingError(f"Failed to parse resume content: {str(e)}")
