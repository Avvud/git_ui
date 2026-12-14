"""Async GitHub OAuth and REST API client."""

from __future__ import annotations

from typing import Any, Dict, Optional

import httpx

GITHUB_AUTHORIZE_URL = "https://github.com/login/oauth/authorize"
GITHUB_TOKEN_URL = "https://github.com/login/oauth/access_token"
GITHUB_API_BASE = "https://api.github.com"
GITHUB_API_VERSION = "2022-11-28"


class GitHubAPIError(Exception):
    """Structured error raised when GitHub API or OAuth returns a failure."""

    def __init__(self, message: str, status_code: int = 502) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def _parse_github_error(response: httpx.Response, fallback: str) -> str:
    """Extract a clean, user-friendly message from a GitHub API error payload."""
    try:
        data = response.json()
    except ValueError:
        return f"{fallback} (HTTP {response.status_code})"

    if isinstance(data, dict):
        errors = data.get("errors")
        if isinstance(errors, list) and errors:
            first_err = errors[0]
            if isinstance(first_err, dict) and first_err.get("message"):
                detail = str(first_err["message"])
                if "already exists" in detail.lower():
                    return "A repository with this name already exists on your GitHub account."
                return detail
        if data.get("error_description"):
            return str(data["error_description"])
        if data.get("message"):
            msg = str(data["message"])
            if response.status_code == 401:
                return "GitHub authorization expired or is invalid. Please reconnect your account."
            if response.status_code == 403 and "rate limit" in msg.lower():
                return "GitHub API rate limit exceeded. Please wait a moment and try again."
            if response.status_code == 403:
                return (
                    "GitHub denied permission for this action. "
                    "Ensure your OAuth scope includes repository creation."
                )
            return msg

    return f"{fallback} (HTTP {response.status_code})"


class GitHubClient:
    """HTTP client wrapper for GitHub OAuth and REST API calls."""

    def __init__(self, timeout: float = 15.0) -> None:
        self.timeout = timeout

    def _api_headers(self, access_token: str) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {access_token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": GITHUB_API_VERSION,
            "User-Agent": "github-repo-connector/1.0",
        }

    async def exchange_code_for_token(
        self,
        *,
        client_id: str,
        client_secret: str,
        code: str,
        redirect_uri: str,
    ) -> Dict[str, Any]:
        """Exchange an OAuth authorization code for an access token."""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    GITHUB_TOKEN_URL,
                    headers={
                        "Accept": "application/json",
                        "User-Agent": "github-repo-connector/1.0",
                    },
                    data={
                        "client_id": client_id,
                        "client_secret": client_secret,
                        "code": code,
                        "redirect_uri": redirect_uri,
                    },
                )
        except httpx.HTTPError as exc:
            raise GitHubAPIError(
                "Unable to reach GitHub OAuth server. Please try again.",
                status_code=502,
            ) from exc

        if response.status_code >= 400:
            raise GitHubAPIError(
                _parse_github_error(response, "Failed to exchange OAuth code"),
                status_code=response.status_code,
            )

        payload = response.json()
        if payload.get("error") or not payload.get("access_token"):
            msg = payload.get("error_description") or payload.get("error") or "OAuth token exchange failed."
            raise GitHubAPIError(str(msg), status_code=400)

        return payload

    async def get_authenticated_user(self, access_token: str) -> Dict[str, Any]:
        """Fetch the authenticated GitHub user's profile."""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{GITHUB_API_BASE}/user",
                    headers=self._api_headers(access_token),
                )
        except httpx.HTTPError as exc:
            raise GitHubAPIError(
                "Unable to reach GitHub API to verify your profile.",
                status_code=502,
            ) from exc

        if response.status_code >= 400:
            raise GitHubAPIError(
                _parse_github_error(response, "Failed to fetch GitHub user profile"),
                status_code=response.status_code,
            )

        return response.json()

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
        """Create a new GitHub repository via POST https://api.github.com/user/repos."""
        payload: Dict[str, Any] = {
            "name": name,
            "description": description,
            "private": private,
            "auto_init": auto_init,
        }
        if gitignore_template:
            payload["gitignore_template"] = gitignore_template
        if license_template:
            payload["license_template"] = license_template

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{GITHUB_API_BASE}/user/repos",
                    headers=self._api_headers(access_token),
                    json=payload,
                )
        except httpx.HTTPError as exc:
            raise GitHubAPIError(
                "Network error while communicating with GitHub API.",
                status_code=502,
            ) from exc

        if response.status_code >= 400:
            raise GitHubAPIError(
                _parse_github_error(response, "Failed to create repository on GitHub"),
                status_code=response.status_code,
            )

        return response.json()
