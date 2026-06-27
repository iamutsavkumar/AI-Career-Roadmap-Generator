"""
Security utilities for Phase 15 Authentication:
- Password hashing/verification via passlib (bcrypt)
- JWT access token creation/decoding via python-jose
"""

import logging
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any

from jose import jwt, JWTError
from passlib.context import CryptContext

from app.config import settings
from app.utils.exceptions import AppException

logger = logging.getLogger(__name__)

_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class InvalidCredentialsError(AppException):
    def __init__(self, message: str = "Incorrect email or password."):
        super().__init__(message, status_code=401)


class InvalidTokenError(AppException):
    def __init__(self, message: str = "Could not validate authentication token."):
        super().__init__(message, status_code=401)


class InactiveUserError(AppException):
    def __init__(self, message: str = "This account has been deactivated."):
        super().__init__(message, status_code=403)


def hash_password(plain_password: str) -> str:
    return _pwd_context.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return _pwd_context.verify(plain_password, hashed_password)
    except Exception as e:
        logger.warning(f"Password verification failed unexpectedly: {e}")
        return False


def create_access_token(subject: str, extra_claims: Optional[Dict[str, Any]] = None) -> str:
    """
    Create a signed JWT access token.
    `subject` is typically the user's id (as a string) per JWT convention ("sub" claim).
    """
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)

    payload = {
        "sub": subject,
        "iat": now,
        "exp": expire,
    }
    if extra_claims:
        payload.update(extra_claims)

    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> Dict[str, Any]:
    """
    Decode and validate a JWT access token.
    Raises InvalidTokenError on any failure (expired, malformed, bad signature).
    """
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except JWTError as e:
        logger.info(f"JWT decode failed: {e}")
        raise InvalidTokenError()
