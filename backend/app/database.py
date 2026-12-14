"""SQLite persistence layer for encrypted OAuth sessions and repository creation history."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class Database:
    """Lightweight SQLite wrapper for sessions and repository creation history."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_schema()

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self.db_path), timeout=10.0)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA foreign_keys = ON;")
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def init_schema(self) -> None:
        """Create database tables and indexes if they do not exist."""
        with self.connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    github_user_id INTEGER NOT NULL,
                    github_login TEXT NOT NULL,
                    github_name TEXT,
                    avatar_url TEXT,
                    profile_url TEXT,
                    public_repos INTEGER NOT NULL DEFAULT 0,
                    total_private_repos INTEGER,
                    encrypted_token TEXT NOT NULL,
                    scope TEXT,
                    created_at TEXT NOT NULL,
                    expires_at TEXT NOT NULL
                );
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS repo_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    github_user_id INTEGER NOT NULL,
                    github_repo_id INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    full_name TEXT NOT NULL,
                    description TEXT,
                    html_url TEXT NOT NULL,
                    clone_url TEXT NOT NULL,
                    ssh_url TEXT,
                    is_private INTEGER NOT NULL DEFAULT 0,
                    auto_init INTEGER NOT NULL DEFAULT 0,
                    gitignore_template TEXT,
                    license_template TEXT,
                    default_branch TEXT,
                    created_at TEXT NOT NULL
                );
                """
            )
            conn.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_repo_history_user_created
                ON repo_history (github_user_id, id DESC);
                """
            )

    def create_session(
        self,
        *,
        session_id: str,
        github_user_id: int,
        github_login: str,
        github_name: Optional[str],
        avatar_url: Optional[str],
        profile_url: Optional[str],
        public_repos: int,
        total_private_repos: Optional[int],
        encrypted_token: str,
        scope: Optional[str],
        ttl_hours: int,
    ) -> None:
        now = datetime.now(timezone.utc)
        expires = now + timedelta(hours=ttl_hours)
        with self.connection() as conn:
            conn.execute(
                """
                DELETE FROM sessions WHERE expires_at <= ?;
                """,
                (now.isoformat(),),
            )
            conn.execute(
                """
                INSERT INTO sessions (
                    session_id, github_user_id, github_login, github_name,
                    avatar_url, profile_url, public_repos, total_private_repos,
                    encrypted_token, scope, created_at, expires_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    session_id,
                    github_user_id,
                    github_login,
                    github_name,
                    avatar_url,
                    profile_url,
                    public_repos,
                    total_private_repos,
                    encrypted_token,
                    scope,
                    now.isoformat(),
                    expires.isoformat(),
                ),
            )

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        now_iso = _utc_now_iso()
        with self.connection() as conn:
            row = conn.execute(
                """
                SELECT * FROM sessions
                WHERE session_id = ? AND expires_at > ?;
                """,
                (session_id, now_iso),
            ).fetchone()
            return dict(row) if row else None

    def update_session_profile(
        self,
        *,
        session_id: str,
        github_login: str,
        github_name: Optional[str],
        avatar_url: Optional[str],
        profile_url: Optional[str],
        public_repos: int,
        total_private_repos: Optional[int],
    ) -> None:
        with self.connection() as conn:
            conn.execute(
                """
                UPDATE sessions
                SET github_login = ?,
                    github_name = ?,
                    avatar_url = ?,
                    profile_url = ?,
                    public_repos = ?,
                    total_private_repos = ?
                WHERE session_id = ?;
                """,
                (
                    github_login,
                    github_name,
                    avatar_url,
                    profile_url,
                    public_repos,
                    total_private_repos,
                    session_id,
                ),
            )

    def delete_session(self, session_id: str) -> None:
        with self.connection() as conn:
            conn.execute(
                "DELETE FROM sessions WHERE session_id = ?;",
                (session_id,),
            )

    def add_repo_history(
        self,
        *,
        github_user_id: int,
        github_repo_id: int,
        name: str,
        full_name: str,
        description: Optional[str],
        html_url: str,
        clone_url: str,
        ssh_url: Optional[str],
        is_private: bool,
        auto_init: bool,
        gitignore_template: Optional[str],
        license_template: Optional[str],
        default_branch: Optional[str],
        created_at: Optional[str] = None,
    ) -> Dict[str, Any]:
        timestamp = created_at or _utc_now_iso()
        with self.connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO repo_history (
                    github_user_id, github_repo_id, name, full_name, description,
                    html_url, clone_url, ssh_url, is_private, auto_init,
                    gitignore_template, license_template, default_branch, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    github_user_id,
                    github_repo_id,
                    name,
                    full_name,
                    description,
                    html_url,
                    clone_url,
                    ssh_url,
                    1 if is_private else 0,
                    1 if auto_init else 0,
                    gitignore_template,
                    license_template,
                    default_branch,
                    timestamp,
                ),
            )
            row = conn.execute(
                "SELECT * FROM repo_history WHERE id = ?;",
                (cursor.lastrowid,),
            ).fetchone()
            return dict(row)

    def list_repo_history(self, github_user_id: int, limit: int = 25) -> List[Dict[str, Any]]:
        with self.connection() as conn:
            rows = conn.execute(
                """
                SELECT * FROM repo_history
                WHERE github_user_id = ?
                ORDER BY id DESC
                LIMIT ?;
                """,
                (github_user_id, limit),
            ).fetchall()
            return [dict(row) for row in rows]
