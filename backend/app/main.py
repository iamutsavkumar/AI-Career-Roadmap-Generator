"""
Application entry point.

Run with:
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
"""

import logging
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.encoders import jsonable_encoder

from app.config import settings
from app.database.session import init_db
from app.utils.exceptions import AppException
from app.api import resume_routes, roadmap_routes, auth_routes, resume_score_routes, job_match_routes, interview_routes, chat_routes, progress_routes, admin_routes
from app.database.session import get_db, SessionLocal
from app.services.auth_service import bootstrap_admin_user

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# App instance
# ---------------------------------------------------------------------------
app = FastAPI(
    title=settings.APP_NAME,
    description="Analyzes a resume and generates a personalized career roadmap.",
    version="1.0.0",
    debug=settings.DEBUG,
)

# ---------------------------------------------------------------------------
# CORS
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Exception handlers
# ---------------------------------------------------------------------------

@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    logger.warning(f"AppException on {request.url.path}: {exc.message}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.__class__.__name__, "detail": exc.message},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    # exc.errors() can include a raw exception object inside the "ctx" field
    # (e.g. when a Pydantic field_validator raises ValueError) which is not
    # directly JSON-serializable. Encode ctx values as strings to keep the
    # response safe while preserving the human-readable error message.
    safe_errors = []
    for err in exc.errors():
        err = dict(err)
        if "ctx" in err:
            err["ctx"] = jsonable_encoder(err["ctx"], custom_encoder={Exception: str})
        safe_errors.append(jsonable_encoder(err, custom_encoder={Exception: str}))

    logger.warning(f"Validation error on {request.url.path}: {safe_errors}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"error": "ValidationError", "detail": safe_errors},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception on {request.url.path}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"error": "InternalServerError", "detail": "An unexpected error occurred."},
    )


# ---------------------------------------------------------------------------
# Startup
# ---------------------------------------------------------------------------

@app.on_event("startup")
async def on_startup():
    logger.info(f"Starting {settings.APP_NAME} in {settings.APP_ENV} mode...")
    init_db()
    logger.info("Database tables ensured.")

    # Optional: create an admin account from ADMIN_BOOTSTRAP_EMAIL/PASSWORD
    # env vars if configured and not already present.
    db = SessionLocal()
    try:
        bootstrap_admin_user(db)
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/", tags=["Health"])
async def root():
    return {"status": "ok", "app": settings.APP_NAME, "version": "1.0.0"}


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy"}


app.include_router(auth_routes.router)
app.include_router(resume_routes.router)
app.include_router(resume_score_routes.router)
app.include_router(job_match_routes.router)
app.include_router(interview_routes.router)
app.include_router(chat_routes.router)
app.include_router(progress_routes.router)
app.include_router(admin_routes.router)
app.include_router(roadmap_routes.router)
