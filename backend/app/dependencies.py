"""Shared FastAPI dependency providers for database, GitHub client, and auth session."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Any, Dict, Optional

from fastapi import Cookie, Depends, HTTPException, status

from app.config import Settings, get_settings
from app.database import Database
from app.github_client import GitHubClient
from app.security import decrypt_token, verify_signed_value

SESSION_COOKIE_NAME = "gh_connector_session"
OAUTH_STATE_COOKIE_NAME = "gh_oauth_state"


@dataclass(frozen=True)
class AuthenticatedSession:
    """Verified backend session containing decrypted GitHub access token."""

    session_id: str
    access_token: str
    record: Dict[str, Any]


@lru_cache(maxsize=1)
def _cached_db(db_path_str: str) -> Database:
    from pathlib import Path

    return Database(Path(db_path_str))


def get_db(settings: Settings = Depends(get_settings)) -> Database:
    """Return the SQLite database instance."""
    return _cached_db(str(settings.database_path))


def get_github_client() -> GitHubClient:
    """Return a GitHub API client instance."""
    return GitHubClient()


def resolve_optional_session(
    session_cookie: Optional[str] = Cookie(default=None, alias=SESSION_COOKIE_NAME),
    settings: Settings = Depends(get_settings),
    db: Database = Depends(get_db),
) -> Optional[AuthenticatedSession]:
    """Resolve and decrypt the current session if present and valid; otherwise return None."""
    session_id = verify_signed_value(session_cookie, settings.session_secret)
    if not session_id:
        return None

    record = db.get_session(session_id)
    if not record:
        return None

    access_token = decrypt_token(record["encrypted_token"], settings.session_secret)
    if not access_token:
        db.delete_session(session_id)
        return None

    return AuthenticatedSession(
        session_id=session_id,
        access_token=access_token,
        record=record,
    )


def require_authenticated_session(
    session: Optional[AuthenticatedSession] = Depends(resolve_optional_session),
) -> AuthenticatedSession:
    """Require an active authenticated GitHub session."""
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated. Please connect your GitHub account.",
        )
    return session
