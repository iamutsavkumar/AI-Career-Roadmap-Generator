"""
Authentication service (Phase 15): user registration, login, and lookups.
"""

import logging
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.user import User
from app.utils.security import hash_password, verify_password, create_access_token
from app.utils.security import InvalidCredentialsError, InactiveUserError
from app.utils.exceptions import AppException
from app.schemas.auth_schemas import UserRegisterRequest, UserLoginRequest, TokenResponse
from app.config import settings

logger = logging.getLogger(__name__)


class EmailAlreadyRegisteredError(AppException):
    def __init__(self, email: str):
        super().__init__(f"An account with email '{email}' already exists.", status_code=409)


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.query(User).filter(User.email == email.lower()).first()


def get_user_by_id(db: Session, user_id: int) -> User | None:
    return db.query(User).filter(User.id == user_id).first()


def register_user(db: Session, payload: UserRegisterRequest) -> User:
    """Create a new user account. Raises EmailAlreadyRegisteredError on duplicate email."""
    existing = get_user_by_email(db, payload.email)
    if existing:
        raise EmailAlreadyRegisteredError(payload.email)

    user = User(
        full_name=payload.full_name,
        email=payload.email.lower(),
        hashed_password=hash_password(payload.password),
    )

    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise EmailAlreadyRegisteredError(payload.email)

    db.refresh(user)
    return user


def authenticate_user(db: Session, payload: UserLoginRequest) -> User:
    """Verify credentials. Raises InvalidCredentialsError / InactiveUserError on failure."""
    user = get_user_by_email(db, payload.email)
    if not user or not verify_password(payload.password, user.hashed_password):
        raise InvalidCredentialsError()

    if not user.is_active:
        raise InactiveUserError()

    return user


def issue_token_for_user(user: User) -> TokenResponse:
    token = create_access_token(subject=str(user.id), extra_claims={"is_admin": user.is_admin})
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        expires_in_minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES,
    )


def bootstrap_admin_user(db: Session) -> None:
    """
    Optionally create an admin account on startup if ADMIN_BOOTSTRAP_EMAIL /
    ADMIN_BOOTSTRAP_PASSWORD are set in the environment and no such user
    exists yet. Safe to call on every startup -- it's a no-op once the
    admin account exists.
    """
    if not settings.ADMIN_BOOTSTRAP_EMAIL or not settings.ADMIN_BOOTSTRAP_PASSWORD:
        return

    existing = get_user_by_email(db, settings.ADMIN_BOOTSTRAP_EMAIL)
    if existing:
        return

    admin = User(
        full_name="Platform Admin",
        email=settings.ADMIN_BOOTSTRAP_EMAIL.lower(),
        hashed_password=hash_password(settings.ADMIN_BOOTSTRAP_PASSWORD),
        is_admin=True,
    )
    db.add(admin)
    db.commit()
    logger.info(f"Bootstrapped admin user: {settings.ADMIN_BOOTSTRAP_EMAIL}")
