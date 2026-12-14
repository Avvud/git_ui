"""Application configuration loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import List

from dotenv import load_dotenv

# Resolve project root (two levels up from backend/app/config.py -> project root)
_APP_DIR = Path(__file__).resolve().parent
_BACKEND_DIR = _APP_DIR.parent
_ROOT_DIR = _BACKEND_DIR.parent

for env_candidate in (_ROOT_DIR / ".env", _BACKEND_DIR / ".env"):
    if env_candidate.exists():
        load_dotenv(env_candidate, override=False)


def _parse_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _parse_csv(value: str | None, default: List[str]) -> List[str]:
    if not value:
        return default
    return [item.strip() for item in value.split(",") if item.strip()]


@dataclass(frozen=True)
class Settings:
    """Immutable runtime configuration."""

    github_client_id: str
    github_client_secret: str
    github_redirect_uri: str
    github_oauth_scope: str
    session_secret: str
    session_ttl_hours: int
    cookie_secure: bool
    frontend_url: str
    cors_origins: List[str]
    database_path: Path

    @property
    def oauth_configured(self) -> bool:
        """Return True when required GitHub OAuth credentials appear configured."""
        placeholders = {
            "",
            "your_github_client_id_here",
            "your_github_client_secret_here",
        }
        return (
            self.github_client_id.strip() not in placeholders
            and self.github_client_secret.strip() not in placeholders
            and bool(self.github_redirect_uri.strip())
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Build and cache application settings from environment variables."""
    db_raw = os.getenv("DATABASE_PATH", "./data/connector.db").strip()
    db_path = Path(db_raw)
    if not db_path.is_absolute():
        db_path = (_ROOT_DIR / db_path).resolve()

    session_secret = os.getenv("SESSION_SECRET", "").strip()
    if not session_secret:
        # Ephemeral fallback only for local dev/testing if unset; production should set SESSION_SECRET.
        session_secret = "dev-ephemeral-secret-change-in-production-min-32"

    ttl_raw = os.getenv("SESSION_TTL_HOURS", "24").strip()
    try:
        session_ttl_hours = max(1, int(ttl_raw))
    except ValueError:
        session_ttl_hours = 24

    return Settings(
        github_client_id=os.getenv("GITHUB_CLIENT_ID", "").strip(),
        github_client_secret=os.getenv("GITHUB_CLIENT_SECRET", "").strip(),
        github_redirect_uri=os.getenv(
            "GITHUB_REDIRECT_URI",
            "http://localhost:8000/api/auth/callback",
        ).strip(),
        github_oauth_scope=os.getenv("GITHUB_OAUTH_SCOPE", "repo").strip() or "repo",
        session_secret=session_secret,
        session_ttl_hours=session_ttl_hours,
        cookie_secure=_parse_bool(os.getenv("COOKIE_SECURE"), default=False),
        frontend_url=os.getenv("FRONTEND_URL", "http://localhost:5173").strip().rstrip("/"),
        cors_origins=_parse_csv(
            os.getenv("BACKEND_CORS_ORIGINS"),
            ["http://localhost:5173", "http://127.0.0.1:5173"],
        ),
        database_path=db_path,
    )
