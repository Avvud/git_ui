"""Repository creation and history endpoints."""

from __future__ import annotations

import asyncio
from typing import List, Set, Tuple

from fastapi import APIRouter, Depends, HTTPException, status

from app.database import Database
from app.dependencies import (
    AuthenticatedSession,
    get_db,
    get_github_client,
    require_authenticated_session,
)
from app.github_client import GitHubAPIError, GitHubClient
from app.schemas import (
    GITIGNORE_TEMPLATES,
    LICENSE_TEMPLATES,
    CreateRepoRequest,
    CreateRepoResponse,
    RepoItemResponse,
)

router = APIRouter(prefix="/api/repos", tags=["repositories"])

_in_flight_lock = asyncio.Lock()
_in_flight_repos: Set[Tuple[int, str]] = set()


def _row_to_repo_item(row: dict) -> RepoItemResponse:
    return RepoItemResponse(
        id=row.get("id"),
        github_repo_id=int(row["github_repo_id"]),
        name=str(row["name"]),
        full_name=str(row["full_name"]),
        description=row.get("description"),
        html_url=str(row["html_url"]),
        clone_url=str(row["clone_url"]),
        ssh_url=row.get("ssh_url"),
        private=bool(row.get("is_private")),
        auto_init=bool(row.get("auto_init")),
        gitignore_template=row.get("gitignore_template"),
        license_template=row.get("license_template"),
        default_branch=row.get("default_branch"),
        created_at=str(row["created_at"]),
    )


@router.get("/templates")
async def get_templates() -> dict:
    """Return supported .gitignore and license template choices."""
    return {
        "gitignore": [
            {"value": key, "label": label} for key, label in GITIGNORE_TEMPLATES.items()
        ],
        "licenses": [
            {"value": key, "label": label} for key, label in LICENSE_TEMPLATES.items()
        ],
    }


@router.get("", response_model=List[RepoItemResponse])
async def list_recent_repositories(
    session: AuthenticatedSession = Depends(require_authenticated_session),
    db: Database = Depends(get_db),
) -> List[RepoItemResponse]:
    """List recently created repositories for the authenticated GitHub user."""
    github_user_id = int(session.record["github_user_id"])
    rows = db.list_repo_history(github_user_id=github_user_id, limit=25)
    return [_row_to_repo_item(row) for row in rows]


@router.post("", response_model=CreateRepoResponse, status_code=status.HTTP_201_CREATED)
async def create_repository(
    payload: CreateRepoRequest,
    session: AuthenticatedSession = Depends(require_authenticated_session),
    db: Database = Depends(get_db),
    github_client: GitHubClient = Depends(get_github_client),
) -> CreateRepoResponse:
    """Create a repository on GitHub and record it in local SQLite history."""
    github_user_id = int(session.record["github_user_id"])
    dedupe_key = (github_user_id, payload.name.lower())

    async with _in_flight_lock:
        if dedupe_key in _in_flight_repos:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Repository '{payload.name}' creation is already in progress.",
            )
        _in_flight_repos.add(dedupe_key)

    try:
        try:
            gh_repo = await github_client.create_repository(
                access_token=session.access_token,
                name=payload.name,
                description=payload.description,
                private=(payload.visibility == "private"),
                auto_init=payload.auto_init,
                gitignore_template=payload.gitignore_template,
                license_template=payload.license_template,
            )
        except GitHubAPIError as exc:
            http_status = exc.status_code if 400 <= exc.status_code < 600 else 502
            raise HTTPException(status_code=http_status, detail=exc.message) from exc

        saved_row = db.add_repo_history(
            github_user_id=github_user_id,
            github_repo_id=int(gh_repo["id"]),
            name=str(gh_repo["name"]),
            full_name=str(gh_repo["full_name"]),
            description=gh_repo.get("description") or payload.description or None,
            html_url=str(gh_repo["html_url"]),
            clone_url=str(gh_repo["clone_url"]),
            ssh_url=gh_repo.get("ssh_url"),
            is_private=bool(gh_repo.get("private", payload.visibility == "private")),
            auto_init=payload.auto_init,
            gitignore_template=payload.gitignore_template,
            license_template=payload.license_template,
            default_branch=gh_repo.get("default_branch"),
            created_at=gh_repo.get("created_at"),
        )
        return CreateRepoResponse(
            message=f"Repository '{gh_repo['full_name']}' created successfully.",
            repository=_row_to_repo_item(saved_row),
        )
    finally:
        async with _in_flight_lock:
            _in_flight_repos.discard(dedupe_key)
