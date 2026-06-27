# Waypoint — AI Career Roadmap Generator (Frontend)

React + Vite + Tailwind dashboard for the AI Career Roadmap Generator
platform (Phases 16–17): role/skill setup, roadmap visualization with
progress tracking, project & certification recommendations, resume
scoring & job-description matching, interview prep, and an AI career
coach chat — all backed by the FastAPI backend from Parts 1–3.

## Setup

```bash
cd frontend
npm install
cp .env.example .env   # adjust VITE_API_BASE_URL if your backend isn't on :8000
npm run dev
```

Visit http://localhost:5173. Make sure the backend is running on
http://localhost:8000 (or whatever `VITE_API_BASE_URL` points to), and that
its `ALLOWED_ORIGINS` env var includes your frontend's origin (CORS).

## Build

```bash
npm run build      # outputs to dist/
npm run preview    # serve the production build locally
```

## Structure

```
src/
  components/        Reusable UI primitives (Card, Button, Sidebar, SkillInput, charts/)
  context/           AuthContext (session/JWT) and CareerContext (target role + skills, shared across pages)
  pages/              One file per route (Dashboard, Roadmap, Projects, Certifications,
                      ResumeAnalysis, InterviewPrep, CareerCoach, Profile, Admin, Login, Register)
  services/           One Axios-based module per backend feature area (authService,
                      resumeService, roadmapService, coachService) + the shared api.js client
```

## Design

The visual identity ("Waypoint") treats the product's core metaphor
literally: a route from where you are to the role you want. The signature
element is a dashed trail line connecting waypoint nodes, used both as a
small logomark and as the actual layout structure of the Roadmap page
(Beginner -> Intermediate -> Advanced nodes connected by a real path, not
a generic card grid). Color and type tokens live in `tailwind.config.js`:
paper/ink for structure, a single route-orange accent for anything
actionable or "the gap to close," sage for completed/positive states, and
a mono type (JetBrains Mono) for skill tags so they read as distinct,
technical tokens against the body copy.

## State sharing across pages

`CareerContext` holds the user's selected `targetRole` and `userSkills`
(persisted to `localStorage`) so that Dashboard, Roadmap, Projects,
Certifications, and Interview Prep all stay in sync without re-asking the
user to re-enter their role/skills on every page. `AuthContext` holds the
logged-in user and exposes `login`/`register`/`logout`; `ProtectedRoute`
redirects unauthenticated users to `/login` and gates `/admin` behind
`user.is_admin`.

## Notes on the resume -> coach/interview-prep handoff

Uploading and parsing a resume on the Resume Analysis page stores the
parsed structured data in `CareerContext.activeResume`. The Interview Prep
page uses this (if present) to generate project-specific interview
questions; if no resume has been uploaded yet, it falls back to
role-generic project questions.

## Known limitations

- The AI Career Coach (`/coach`) requires `OPENAI_API_KEY` or
  `GEMINI_API_KEY` to be set on the backend (matching `LLM_PROVIDER`). With
  neither configured, the chat endpoint returns a clear 503 with an
  actionable message, which the UI surfaces inline rather than crashing.
- Bundle size is ~675KB minified (recharts + lucide-react are the largest
  contributors). For a production deployment, consider route-based code
  splitting via `React.lazy()`.
