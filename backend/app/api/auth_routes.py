"""
API routes for Authentication (Phase 15).

Endpoints:
    POST /api/auth/register -> create a new account, returns user + token
    POST /api/auth/login    -> authenticate, returns token
    GET  /api/auth/profile  -> current authenticated user's profile
    POST /api/auth/logout   -> stateless logout acknowledgement (see note below)
"""

import logging
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.user import User
from app.schemas.auth_schemas import (
    UserRegisterRequest,
    UserLoginRequest,
    RegisterResponse,
    TokenResponse,
    UserProfileResponse,
)
from app.services.auth_service import register_user, authenticate_user, issue_token_for_user
from app.dependencies.auth_dependencies import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user account",
)
async def register(payload: UserRegisterRequest, db: Session = Depends(get_db)):
    user = register_user(db, payload)
    token = issue_token_for_user(user)
    return RegisterResponse(user=UserProfileResponse.model_validate(user), token=token)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Authenticate and receive a JWT access token",
)
async def login(payload: UserLoginRequest, db: Session = Depends(get_db)):
    user = authenticate_user(db, payload)
    return issue_token_for_user(user)


@router.get(
    "/profile",
    response_model=UserProfileResponse,
    summary="Get the current authenticated user's profile",
)
async def profile(current_user: User = Depends(get_current_user)):
    return current_user


@router.post(
    "/logout",
    status_code=status.HTTP_200_OK,
    summary="Log out the current session",
)
async def logout(current_user: User = Depends(get_current_user)):
    """
    JWTs are stateless, so the server can't unilaterally invalidate a token
    that's already been issued without a revocation list. This endpoint
    requires a valid token (confirming the client *can* log out) and
    instructs the client to discard it; the token will also expire
    naturally at JWT_ACCESS_TOKEN_EXPIRE_MINUTES.
    """
    return {"message": "Logged out successfully. Please discard your access token."}
