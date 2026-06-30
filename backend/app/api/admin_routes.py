"""
API routes for the Admin Panel (Phase 20).

All endpoints require an admin account (get_current_admin_user, Phase 15
role-based access control) -- a regular authenticated user gets a 403.

Endpoints:
    GET   /api/admin/stats                  -> platform-wide analytics
    GET   /api/admin/users                  -> list all users
    PATCH /api/admin/users/{user_id}/status -> activate/deactivate a user
"""

import logging
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database.session import get_db
from app.models.user import User
from app.dependencies.auth_dependencies import get_current_admin_user
from app.schemas.admin_schemas import AdminStatsResponse
from app.schemas.auth_schemas import UserProfileResponse
from app.services.admin_service import get_admin_stats, list_all_users, set_user_active_status

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/admin", tags=["Admin"])


class UserStatusUpdateRequest(BaseModel):
    is_active: bool


@router.get(
    "/stats",
    response_model=AdminStatsResponse,
    summary="Platform-wide usage analytics (admin only)",
)
async def admin_stats(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    return get_admin_stats(db)


@router.get(
    "/users",
    response_model=list[UserProfileResponse],
    summary="List all registered users (admin only)",
)
async def admin_list_users(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    return list_all_users(db, skip=skip, limit=limit)


@router.patch(
    "/users/{user_id}/status",
    response_model=UserProfileResponse,
    summary="Activate or deactivate a user account (admin only)",
)
async def admin_update_user_status(
    user_id: int,
    payload: UserStatusUpdateRequest,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    return set_user_active_status(db, user_id, payload.is_active)
