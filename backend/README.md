# AI Career Roadmap Generator — Backend (Phase 1–10)

FastAPI backend covering:
- **Phase 1** — Project structure
- **Phase 2** — Resume upload + PDF text extraction
- **Phase 3** — Structured resume parsing (name, email, phone, skills, education, projects, certifications)
- **Phase 4** — Career role database (10 roles with skills, tools, certifications, projects)
- **Phase 5** — Skill Gap Analysis Engine (exact, alias/synonym, fuzzy, optional semantic matching)
- **Phase 6** — Learning Roadmap Generator (Beginner/Intermediate/Advanced)
- **Phase 7** — Project Recommendation Engine
- **Phase 8** — Certification Recommendation Engine (ranked by relevance)
- **Phase 9** — Timeline Prediction (hours/week -> week-by-week plan)
- **Phase 10** — New API endpoints wiring Phases 5–9 together

## Setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt

# Download the spaCy English model (used as a fallback for name detection).
# If this fails in a restricted/offline network, the app still works —
# name extraction degrades to a regex-only heuristic.
python -m spacy download en_core_web_sm
```

**Note on sentence-transformers:** it's listed in `requirements.txt` for the
optional semantic-matching pass in the Skill Gap Engine, but it (and its
`torch` dependency) is large — multiple GB once CUDA wheels are included on
Linux. If your environment is disk-constrained, you can skip it:
```bash
pip install -r requirements.txt --no-deps  # then install the rest manually, omitting sentence-transformers
```
The app detects its absence automatically and falls back to alias + fuzzy
matching only (see `app/utils/embedding_loader.py`). No code changes needed
either way — matching quality is still strong without it, since the alias
table already covers the synonym cases (ML/JS/PyTorch-Torch, etc.) the
prompt called out.

## Run

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- Interactive API docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health

## Endpoints

### Resume (Phase 2–3)
| Method | Path | Description |
|---|---|---|
| POST | `/api/upload-resume` | Upload a PDF, extract raw text, persist record |
| POST | `/api/parse-resume/{resume_id}` | Parse stored text into structured fields |
| GET | `/api/resumes` | List resume records |
| GET | `/api/resumes/{resume_id}` | Get one resume record |
| DELETE | `/api/resumes/{resume_id}` | Delete a resume record + its file |

### Career Roadmap (Phase 4–10)
| Method | Path | Description |
|---|---|---|
| GET | `/api/career-roles` | List all 10 available target roles |
| GET | `/api/career-roles/{role_name}` | Full requirements for one role |
| POST | `/api/skill-gap-analysis` | Compare user skills vs target role |
| POST | `/api/generate-roadmap` | Leveled Beginner/Intermediate/Advanced roadmap |
| POST | `/api/recommend-projects` | Hands-on projects for missing skills |
| POST | `/api/recommend-certifications` | Ranked certification recommendations |
| POST | `/api/predict-timeline` | Hours/week -> estimated completion + weekly plan |

### Example: full roadmap flow

```bash
curl -X POST http://localhost:8000/api/skill-gap-analysis \
  -H "Content-Type: application/json" \
  -d '{"user_skills": ["Python", "HTML", "CSS"], "target_role": "Machine Learning Engineer"}'
# -> {"matched_skills": ["Python"], "missing_skills": [...], "skill_match_percentage": 5.3, ...}

curl -X POST http://localhost:8000/api/generate-roadmap \
  -H "Content-Type: application/json" \
  -d '{"user_skills": ["Python", "HTML", "CSS"], "target_role": "Machine Learning Engineer"}'
# -> {"beginner": {...}, "intermediate": {...}, "advanced": {...}, "total_estimated_weeks": 46}

curl -X POST http://localhost:8000/api/predict-timeline \
  -H "Content-Type: application/json" \
  -d '{"user_skills": ["Python", "HTML", "CSS"], "target_role": "Machine Learning Engineer", "hours_per_week": 15}'
# -> {"estimated_weeks": 32, "estimated_months": 7.4, "weekly_plan": [...]}
```

## Configuration

All configuration lives in `.env` (see `app/config.py` for the full schema):

- `UPLOAD_DIR`, `MAX_FILE_SIZE_MB`, `ALLOWED_EXTENSIONS` — upload constraints
- `DATABASE_URL` — SQLite by default, swappable for Postgres/MySQL via SQLAlchemy
- `ALLOWED_ORIGINS` — CORS origins for the React frontend
- `SPACY_MODEL`, `SENTENCE_TRANSFORMER_MODEL` — NLP model names

## Design notes

### Resume parsing (Phase 1–3)
- **PDF extraction** (`app/services/pdf_service.py`) tries `pdfplumber` first (better layout fidelity) and falls back to `PyPDF2` automatically.
- **Resume parsing** (`app/services/resume_parser_service.py`) splits text into sections by header keywords, then runs targeted extractors per section. Project/education entries are split using blank lines when present, falling back to a "title line vs. description line" heuristic for PDFs that collapse blank-line spacing into single newlines.
- **Name extraction** scans the first few header lines for a capitalized 1–4 word line that isn't contact info, then falls back to spaCy NER (`PERSON` entity) if available.

### Skill matching & taxonomy (Phase 1, 5)
- **Skills matching** (`app/utils/skills_taxonomy.py`) uses a canonical-skill → alias map with word-boundary regex matching, validated at import time to reject alias collisions (e.g. "postgresql" can't map to both "SQL" and "PostgreSQL").
- **Skill Gap Engine** (`app/services/skill_gap_service.py`) applies matching tiers in order: exact → alias/synonym → fuzzy (RapidFuzz) → optional semantic (sentence-transformers). Fuzzy matching deliberately excludes strings ≤3 characters on either side of the comparison — RapidFuzz's `WRatio` uses partial-ratio scoring for length-mismatched pairs, which causes short abbreviations like "JS" to falsely score high against any string that merely *contains* "js" as a substring (e.g. "Vue.js"). Short forms are resolved via the alias table instead, which doesn't have this failure mode.
- Each required skill is matched **at most once**, using the highest-confidence method that succeeds.

### Career role database (Phase 4)
- Stored as static JSON (`app/data/career_roles.json`) covering all 10 requested roles, loaded once and cached via `functools.lru_cache`.
- A validation script (run during development, not at runtime) cross-checked every skill/certification referenced by a role against the skills taxonomy and certification metadata to catch typos/mismatches before shipping.
- Role-name lookup is case-insensitive (`resolve_role_name`), so "ai engineer" and "AI Engineer" resolve to the same entry.

### Roadmap, projects, certifications, timeline (Phase 6–9)
- **Roadmap** (`app/services/roadmap_service.py`) buckets missing skills into Beginner/Intermediate/Advanced via a static skill-level taxonomy (`app/utils/skill_levels.py`), with transparent per-level time estimates (1.5 / 2.5 / 4 weeks per skill at a 10 hr/week reference pace).
- **Projects** (`app/services/project_recommendation_service.py`) maps missing skills to a curated project catalog (`app/data/project_recommendations.json`), walking skills in the role's original (importance) order so foundational gaps get project priority, deduplicating by title, and capping results.
- **Certifications** (`app/services/certification_service.py`) ranks a role's certifications by how many of the user's *currently missing* skills each one addresses, with a level-fit bonus that favors beginner certs for users early in their journey and advanced certs for users close to role-ready.
- **Timeline** (`app/services/timeline_service.py`) converts the roadmap's per-skill week estimates into hours (at the same 10 hr/week reference pace), then re-spreads those hours across the user's actual `hours_per_week` to build a concrete week-by-week plan. Includes a safety cap (520 weeks) against pathological inputs like near-zero hours/week.

All custom errors (`app/utils/exceptions.py`) are mapped to clean JSON responses by handlers registered in `app/main.py` — no raw stack traces leak to clients, including for unknown role names (404 with the list of valid roles).

## Tested behavior

Every endpoint was exercised end-to-end via real HTTP requests against a running server (not just unit-style function calls): all 10 roles validated across skill-gap, roadmap, project, and certification endpoints; the exact synonym examples from the spec (ML=Machine Learning, JS=JavaScript, PyTorch≈Torch) verified correct; a short-string fuzzy-matching false positive (JS incorrectly matching Vue.js) was caught and fixed; input validation (empty skills list, negative hours/week) and unknown-role handling verified to return clean 422/404 responses.

