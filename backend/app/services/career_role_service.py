"""
Career Role Database service (Phase 4).

Loads the static role-requirements dataset from app/data/career_roles.json
and exposes lookup functions used by the skill-gap, roadmap, project,
certification, and timeline services in later phases.
"""

import json
import logging
import os
from functools import lru_cache
from typing import Dict, List, Optional

from app.schemas.career_role_schemas import CareerRole
from app.utils.exceptions import AppException

logger = logging.getLogger(__name__)

_DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "career_roles.json")


class RoleNotFoundError(AppException):
    def __init__(self, role: str, available_roles: Optional[List[str]] = None):
        suggestions = ""
        if available_roles:
            suggestions = f" Available roles: {', '.join(available_roles)}"
        super().__init__(
            f"Target role '{role}' was not found in the career role database.{suggestions}",
            status_code=404,
        )


@lru_cache(maxsize=1)
def _load_role_data() -> Dict[str, dict]:
    """
    Load the career roles JSON once and cache it for the process lifetime.
    Returns a dict keyed by exact role name -> role data dict.
    """
    try:
        with open(_DATA_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        logger.info(f"Loaded {len(data)} career roles from {_DATA_PATH}")
        return data
    except FileNotFoundError:
        logger.error(f"Career role data file not found at {_DATA_PATH}")
        raise AppException("Career role database file is missing.", status_code=500)
    except json.JSONDecodeError as e:
        logger.error(f"Career role data file is malformed: {e}")
        raise AppException("Career role database file is malformed.", status_code=500)


def get_all_role_names() -> List[str]:
    """Return all available role names, in dataset order."""
    return list(_load_role_data().keys())


def _normalize(name: str) -> str:
    return name.strip().lower()


@lru_cache(maxsize=1)
def _normalized_role_lookup() -> Dict[str, str]:
    """Build a normalized-name -> exact-name lookup for case-insensitive matching."""
    return {_normalize(role): role for role in _load_role_data().keys()}


def resolve_role_name(target_role: str) -> Optional[str]:
    """
    Resolve a user-provided role string to the exact dataset key,
    tolerating case differences and surrounding whitespace.
    Returns None if no exact (case-insensitive) match is found.
    """
    return _normalized_role_lookup().get(_normalize(target_role))


def get_role(target_role: str) -> CareerRole:
    """
    Fetch full requirements for a given role name (case-insensitive).
    Raises RoleNotFoundError if the role isn't in the database.
    """
    exact_name = resolve_role_name(target_role)
    if exact_name is None:
        raise RoleNotFoundError(target_role, available_roles=get_all_role_names())

    data = _load_role_data()[exact_name]
    return CareerRole(**data)


def get_role_required_skills(target_role: str) -> List[str]:
    """Convenience accessor: just the skills list for a role (skills + tools combined)."""
    role = get_role(target_role)
    # Tools are treated as part of the technical requirement set for gap analysis,
    # since e.g. "Docker" or "Git" are commonly screened for like skills are.
    combined = list(dict.fromkeys(role.skills + role.tools))
    return combined
