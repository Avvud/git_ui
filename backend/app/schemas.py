"""Pydantic schemas and validation rules for the GitHub Repository Connector."""

from __future__ import annotations

import re
from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator

REPO_NAME_PATTERN = re.compile(r"^[A-Za-z0-9._-]{1,100}$")

GITIGNORE_TEMPLATES: dict[str, str] = {
    "Python": "Python",
    "Node": "Node.js",
    "Java": "Java",
    "C++": "C++",
    "Go": "Go",
    "Rust": "Rust",
    "Ruby": "Ruby",
    "VisualStudio": "Visual Studio",
}

LICENSE_TEMPLATES: dict[str, str] = {
    "mit": "MIT",
    "apache-2.0": "Apache 2.0",
    "gpl-3.0": "GPL 3.0",
}


def validate_github_repo_name(raw_name: str) -> str:
    """Validate and normalize a GitHub repository name."""
    name = raw_name.strip()
    if not name:
        raise ValueError("Repository name is required.")
    if len(name) > 100:
        raise ValueError("Repository name must be 100 characters or fewer.")
    if name in {".", ".."}:
        raise ValueError("Repository name cannot be '.' or '..'.")
    if name.startswith(".") or name.endswith("."):
        raise ValueError("Repository name cannot start or end with a period.")
    if name.lower().endswith(".git"):
        raise ValueError("Repository name cannot end with '.git'.")
    if not REPO_NAME_PATTERN.match(name):
        raise ValueError(
            "Repository name may only contain ASCII letters, digits, '.', '-', and '_'."
        )
    return name


class UserProfileResponse(BaseModel):
    """Public profile summary returned to the frontend (never includes tokens)."""

    connected: bool
    oauth_configured: bool = True
    github_user_id: Optional[int] = None
    username: Optional[str] = None
    name: Optional[str] = None
    avatar_url: Optional[str] = None
    profile_url: Optional[str] = None
    public_repos: Optional[int] = None
    total_private_repos: Optional[int] = None
    total_repos: Optional[int] = None


class CreateRepoRequest(BaseModel):
    """Payload received from the React repository creation form."""

    name: str = Field(..., min_length=1, max_length=100)
    description: str = Field(default="", max_length=350)
    visibility: Literal["public", "private"] = "public"
    auto_init: bool = True
    gitignore_template: Optional[str] = None
    license_template: Optional[str] = None

    @field_validator("name")
    @classmethod
    def check_name(cls, value: str) -> str:
        return validate_github_repo_name(value)

    @field_validator("description")
    @classmethod
    def clean_description(cls, value: str) -> str:
        return value.strip()

    @field_validator("gitignore_template")
    @classmethod
    def check_gitignore(cls, value: Optional[str]) -> Optional[str]:
        if value is None or value.strip() == "" or value.strip().lower() == "none":
            return None
        cleaned = value.strip()
        if cleaned == "Node.js":
            cleaned = "Node"
        if cleaned not in GITIGNORE_TEMPLATES:
            raise ValueError(f"Unsupported .gitignore template: '{cleaned}'.")
        return cleaned

    @field_validator("license_template")
    @classmethod
    def check_license(cls, value: Optional[str]) -> Optional[str]:
        if value is None or value.strip() == "" or value.strip().lower() == "none":
            return None
        cleaned = value.strip().lower()
        if cleaned not in LICENSE_TEMPLATES:
            raise ValueError(f"Unsupported license template: '{cleaned}'.")
        return cleaned


class RepoItemResponse(BaseModel):
    """Repository metadata returned after creation and in history lists."""

    id: Optional[int] = None
    github_repo_id: int
    name: str
    full_name: str
    description: Optional[str] = None
    html_url: str
    clone_url: str
    ssh_url: Optional[str] = None
    private: bool
    auto_init: bool
    gitignore_template: Optional[str] = None
    license_template: Optional[str] = None
    default_branch: Optional[str] = None
    created_at: str


class CreateRepoResponse(BaseModel):
    """Response returned when a repository is successfully created on GitHub."""

    message: str
    repository: RepoItemResponse
