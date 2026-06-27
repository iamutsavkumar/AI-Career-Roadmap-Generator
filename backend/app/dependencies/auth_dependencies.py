"""
FastAPI dependencies for protecting routes with JWT authentication
(Phase 15). Use `get_current_user` for any endpoint that requires login,
and `get_current_admin_user` for admin-only endpoints (Phase 20).
"""

from typing import Optional
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.user import User
from app.utils.security import decode_access_token, InvalidTokenError, InactiveUserError
from app.utils.exceptions import AppException
from app.services.auth_service import get_user_by_id

# tokenUrl is documentation-only here (points Swagger UI's "Authorize" flow
# at the login endpoint); actual auth uses the bearer token directly.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=False)


class ForbiddenError(AppException):
    def __init__(self, message: str = "You do not have permission to perform this action."):
        super().__init__(message, status_code=403)


async def get_current_user(
    token: Optional[str] = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    if not token:
        raise InvalidTokenError("Not authenticated. Provide a Bearer token.")

    payload = decode_access_token(token)
    user_id_raw = payload.get("sub")
    if user_id_raw is None:
        raise InvalidTokenError()

    try:
        user_id = int(user_id_raw)
    except (TypeError, ValueError):
        raise InvalidTokenError()

    user = get_user_by_id(db, user_id)
    if user is None:
        raise InvalidTokenError("User account no longer exists.")
    if not user.is_active:
        raise InactiveUserError()

    return user


async def get_current_admin_user(current_user: User = Depends(get_current_user)) -> User:
    if not current_user.is_admin:
        raise ForbiddenError("Admin privileges are required for this action.")
    return current_user
