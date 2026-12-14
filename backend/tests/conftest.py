"""Shared pytest fixtures for backend API and database tests."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, Optional

import pytest
from fastapi.testclient import TestClient

# Ensure backend/ is importable as root for `import app`
BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.config import Settings
from app.database import Database
from app.dependencies import get_db, get_github_client
from app.github_client import GitHubAPIError
from app.main import create_app


class FakeGitHubClient:
    """Deterministic in-memory mock of GitHubClient for testing routes."""

    def __init__(self) -> None:
        self.user_profile: Dict[str, Any] = {
            "id": 424242,
            "login": "octocat-test",
            "name": "Octo Tester",
            "avatar_url": "https://avatars.githubusercontent.com/u/424242?v=4",
            "html_url": "https://github.com/octocat-test",
            "public_repos": 12,
            "total_private_repos": 3,
        }
        self.created_calls: list[Dict[str, Any]] = []
        self.create_error: Optional[GitHubAPIError] = None
        self.profile_error: Optional[GitHubAPIError] = None

    async def exchange_code_for_token(
        self,
        *,
        client_id: str,
        client_secret: str,
        code: str,
        redirect_uri: str,
    ) -> Dict[str, Any]:
        if code == "bad-code":
            raise GitHubAPIError("Bad verification code.", status_code=400)
        return {
            "access_token": "gho_super_secret_test_token_12345",
            "token_type": "bearer",
            "scope": "repo",
        }

    async def get_authenticated_user(self, access_token: str) -> Dict[str, Any]:
        if self.profile_error:
            raise self.profile_error
        return dict(self.user_profile)

    async def create_repository(
        self,
        *,
        access_token: str,
        name: str,
        description: str,
        private: bool,
        auto_init: bool,
        gitignore_template: Optional[str] = None,
        license_template: Optional[str] = None,
    ) -> Dict[str, Any]:
        if self.create_error:
            raise self.create_error

        self.created_calls.append(
            {
                "access_token": access_token,
                "name": name,
                "description": description,
                "private": private,
                "auto_init": auto_init,
                "gitignore_template": gitignore_template,
                "license_template": license_template,
            }
        )
        repo_id = 9000 + len(self.created_calls)
        login = self.user_profile["login"]
        return {
            "id": repo_id,
            "name": name,
            "full_name": f"{login}/{name}",
            "description": description,
            "private": private,
            "html_url": f"https://github.com/{login}/{name}",
            "clone_url": f"https://github.com/{login}/{name}.git",
            "ssh_url": f"git@github.com:{login}/{name}.git",
            "default_branch": "main",
            "created_at": "2026-12-14T17:00:00Z",
        }


@pytest.fixture()
def test_settings(tmp_path: Path) -> Settings:
    return Settings(
        github_client_id="test_client_id",
        github_client_secret="test_client_secret",
        github_redirect_uri="http://localhost:8000/api/auth/callback",
        github_oauth_scope="repo",
        session_secret="test-session-secret-with-plenty-of-entropy-12345",
        session_ttl_hours=24,
        cookie_secure=False,
        frontend_url="http://localhost:5173",
        cors_origins=["http://localhost:5173"],
        database_path=tmp_path / "test_connector.db",
    )


@pytest.fixture()
def test_db(test_settings: Settings) -> Database:
    return Database(test_settings.database_path)


@pytest.fixture()
def fake_github() -> FakeGitHubClient:
    return FakeGitHubClient()


@pytest.fixture()
def client(
    test_settings: Settings,
    test_db: Database,
    fake_github: FakeGitHubClient,
) -> TestClient:
    from app.config import get_settings

    app = create_app()
    app.dependency_overrides[get_settings] = lambda: test_settings
    app.dependency_overrides[get_db] = lambda: test_db
    app.dependency_overrides[get_github_client] = lambda: fake_github
    return TestClient(app)
