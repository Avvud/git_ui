"""Tests for GitHub OAuth flow, session cookies, and token security."""

from urllib.parse import parse_qs, urlparse

from fastapi.testclient import TestClient

from app.database import Database


def test_me_unauthenticated_returns_disconnected(client: TestClient) -> None:
    res = client.get("/api/auth/me")
    assert res.status_code == 200
    body = res.json()
    assert body["connected"] is False
    assert body["oauth_configured"] is True
    assert body["username"] is None


def test_oauth_login_and_callback_flow(client: TestClient, test_db: Database) -> None:
    login_res = client.get("/api/auth/login", follow_redirects=False)
    assert login_res.status_code == 302
    location = login_res.headers["location"]
    parsed = urlparse(location)
    assert parsed.netloc == "github.com"
    assert parsed.path == "/login/oauth/authorize"
    params = parse_qs(parsed.query)
    assert params["client_id"] == ["test_client_id"]
    assert params["scope"] == ["repo"]
    state = params["state"][0]

    # Tampered state must fail cleanly
    bad_cb = client.get(
        f"/api/auth/callback?code=valid-code&state=wrong-state",
        follow_redirects=False,
    )
    assert bad_cb.status_code == 302
    assert "auth_error=" in bad_cb.headers["location"]

    # Re-initiate login to get a fresh state cookie
    login_res2 = client.get("/api/auth/login", follow_redirects=False)
    state2 = parse_qs(urlparse(login_res2.headers["location"]).query)["state"][0]

    cb_res = client.get(
        f"/api/auth/callback?code=valid-code&state={state2}",
        follow_redirects=False,
    )
    assert cb_res.status_code == 302
    assert cb_res.headers["location"] == "http://localhost:5173/"
    assert "gh_connector_session" in cb_res.cookies

    # Verify token is encrypted in SQLite (never stored in plaintext)
    with test_db.connection() as conn:
        rows = conn.execute("SELECT encrypted_token FROM sessions").fetchall()
        assert len(rows) == 1
        assert "gho_super_secret_test_token_12345" not in rows[0]["encrypted_token"]

    # Fetch profile without exposing token
    me_res = client.get("/api/auth/me")
    assert me_res.status_code == 200
    me_body = me_res.json()
    assert me_body["connected"] is True
    assert me_body["username"] == "octocat-test"
    assert me_body["total_repos"] == 15
    assert "access_token" not in me_res.text
    assert "gho_super_secret_test_token_12345" not in me_res.text

    # Logout disconnects and clears session
    logout_res = client.post("/api/auth/logout")
    assert logout_res.status_code == 200
    assert logout_res.json() == {"disconnected": True}

    me_after = client.get("/api/auth/me")
    assert me_after.json()["connected"] is False
