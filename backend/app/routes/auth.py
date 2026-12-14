"""GitHub OAuth authentication and session management routes."""

from __future__ import annotations

import hmac
from typing import Optional
from urllib.parse import urlencode

from fastapi import APIRouter, Cookie, Depends, Query, Response
from fastapi.responses import RedirectResponse

from app.config import Settings, get_settings
from app.database import Database
from app.dependencies import (
    OAUTH_STATE_COOKIE_NAME,
    SESSION_COOKIE_NAME,
    AuthenticatedSession,
    get_db,
    get_github_client,
    resolve_optional_session,
)
from app.github_client import GITHUB_AUTHORIZE_URL, GitHubAPIError, GitHubClient
from app.schemas import UserProfileResponse
from app.security import (
    encrypt_token,
    generate_random_token,
    sign_value,
    verify_signed_value,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _frontend_error_redirect(frontend_url: str, message: str) -> RedirectResponse:
    query = urlencode({"auth_error": message})
    return RedirectResponse(url=f"{frontend_url}/?{query}", status_code=302)


@router.get("/login")
async def login(settings: Settings = Depends(get_settings)) -> RedirectResponse:
    """Start the GitHub OAuth 2.0 Authorization Code flow."""
    if not settings.oauth_configured:
        return _frontend_error_redirect(
            settings.frontend_url,
            "GitHub OAuth credentials are not configured on the server. "
            "Set GITHUB_CLIENT_ID and GITHUB_CLIENT_SECRET in your .env file.",
        )

    state = generate_random_token(32)
    signed_state = sign_value(state, settings.session_secret)

    params = urlencode(
        {
            "client_id": settings.github_client_id,
            "redirect_uri": settings.github_redirect_uri,
            "scope": settings.github_oauth_scope,
            "state": state,
        }
    )
    response = RedirectResponse(url=f"{GITHUB_AUTHORIZE_URL}?{params}", status_code=302)
    response.set_cookie(
        key=OAUTH_STATE_COOKIE_NAME,
        value=signed_state,
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
        max_age=600,
        path="/",
    )
    return response


@router.get("/callback")
async def callback(
    code: Optional[str] = Query(default=None),
    state: Optional[str] = Query(default=None),
    error: Optional[str] = Query(default=None),
    error_description: Optional[str] = Query(default=None),
    oauth_state_cookie: Optional[str] = Cookie(default=None, alias=OAUTH_STATE_COOKIE_NAME),
    settings: Settings = Depends(get_settings),
    db: Database = Depends(get_db),
    github_client: GitHubClient = Depends(get_github_client),
) -> RedirectResponse:
    """Handle GitHub OAuth callback, verify CSRF state, and store encrypted session."""
    if error:
        msg = error_description or "GitHub authorization was cancelled or denied."
        resp = _frontend_error_redirect(settings.frontend_url, msg)
        resp.delete_cookie(key=OAUTH_STATE_COOKIE_NAME, path="/")
        return resp

    if not settings.oauth_configured:
        return _frontend_error_redirect(
            settings.frontend_url,
            "GitHub OAuth is not configured on the server.",
        )

    expected_state = verify_signed_value(oauth_state_cookie, settings.session_secret)
    if not expected_state or not state or not hmac.compare_digest(expected_state, state):
        resp = _frontend_error_redirect(
            settings.frontend_url,
            "Invalid OAuth state parameter. Please try connecting again.",
        )
        resp.delete_cookie(key=OAUTH_STATE_COOKIE_NAME, path="/")
        return resp

    if not code:
        resp = _frontend_error_redirect(
            settings.frontend_url,
            "Missing authorization code from GitHub.",
        )
        resp.delete_cookie(key=OAUTH_STATE_COOKIE_NAME, path="/")
        return resp

    try:
        token_data = await github_client.exchange_code_for_token(
            client_id=settings.github_client_id,
            client_secret=settings.github_client_secret,
            code=code,
            redirect_uri=settings.github_redirect_uri,
        )
        access_token = str(token_data["access_token"])
        user_data = await github_client.get_authenticated_user(access_token)
    except GitHubAPIError as exc:
        resp = _frontend_error_redirect(settings.frontend_url, exc.message)
        resp.delete_cookie(key=OAUTH_STATE_COOKIE_NAME, path="/")
        return resp

    session_id = generate_random_token(32)
    encrypted_token = encrypt_token(access_token, settings.session_secret)

    public_repos = int(user_data.get("public_repos") or 0)
    raw_private = user_data.get("total_private_repos")
    if raw_private is None:
        raw_private = user_data.get("owned_private_repos")
    total_private = int(raw_private) if raw_private is not None else None

    db.create_session(
        session_id=session_id,
        github_user_id=int(user_data["id"]),
        github_login=str(user_data["login"]),
        github_name=user_data.get("name"),
        avatar_url=user_data.get("avatar_url"),
        profile_url=user_data.get("html_url"),
        public_repos=public_repos,
        total_private_repos=total_private,
        encrypted_token=encrypted_token,
        scope=token_data.get("scope"),
        ttl_hours=settings.session_ttl_hours,
    )

    response = RedirectResponse(url=f"{settings.frontend_url}/", status_code=302)
    response.delete_cookie(key=OAUTH_STATE_COOKIE_NAME, path="/")
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=sign_value(session_id, settings.session_secret),
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
        max_age=settings.session_ttl_hours * 3600,
        path="/",
    )
    return response


@router.get("/me", response_model=UserProfileResponse)
async def get_current_user(
    response: Response,
    refresh: bool = Query(default=True),
    session: Optional[AuthenticatedSession] = Depends(resolve_optional_session),
    settings: Settings = Depends(get_settings),
    db: Database = Depends(get_db),
    github_client: GitHubClient = Depends(get_github_client),
) -> UserProfileResponse:
    """Return the currently authenticated user's GitHub profile (without tokens)."""
    if session is None:
        return UserProfileResponse(
            connected=False,
            oauth_configured=settings.oauth_configured,
        )

    record = session.record
    login = record["github_login"]
    name = record.get("github_name")
    avatar_url = record.get("avatar_url")
    profile_url = record.get("profile_url")
    public_repos = int(record.get("public_repos") or 0)
    total_private_repos = record.get("total_private_repos")

    if refresh:
        try:
            user_data = await github_client.get_authenticated_user(session.access_token)
            login = str(user_data["login"])
            name = user_data.get("name")
            avatar_url = user_data.get("avatar_url")
            profile_url = user_data.get("html_url")
            public_repos = int(user_data.get("public_repos") or 0)
            raw_private = user_data.get("total_private_repos")
            if raw_private is None:
                raw_private = user_data.get("owned_private_repos")
            total_private_repos = int(raw_private) if raw_private is not None else None

            db.update_session_profile(
                session_id=session.session_id,
                github_login=login,
                github_name=name,
                avatar_url=avatar_url,
                profile_url=profile_url,
                public_repos=public_repos,
                total_private_repos=total_private_repos,
            )
        except GitHubAPIError as exc:
            if exc.status_code == 401:
                db.delete_session(session.session_id)
                response.delete_cookie(key=SESSION_COOKIE_NAME, path="/")
                return UserProfileResponse(
                    connected=False,
                    oauth_configured=settings.oauth_configured,
                )

    total_repos = public_repos + (int(total_private_repos) if total_private_repos is not None else 0)
    return UserProfileResponse(
        connected=True,
        oauth_configured=settings.oauth_configured,
        github_user_id=int(record["github_user_id"]),
        username=login,
        name=name,
        avatar_url=avatar_url,
        profile_url=profile_url,
        public_repos=public_repos,
        total_private_repos=total_private_repos,
        total_repos=total_repos,
    )


@router.post("/logout")
async def logout(
    response: Response,
    session: Optional[AuthenticatedSession] = Depends(resolve_optional_session),
    db: Database = Depends(get_db),
) -> dict[str, bool]:
    """Disconnect the user's GitHub account by removing their backend session."""
    if session is not None:
        db.delete_session(session.session_id)
    response.delete_cookie(key=SESSION_COOKIE_NAME, path="/")
    return {"disconnected": True}
