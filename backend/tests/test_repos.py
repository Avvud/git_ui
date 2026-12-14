"""Tests for repository creation, history persistence, and error handling."""

from urllib.parse import parse_qs, urlparse

from fastapi.testclient import TestClient

from app.github_client import GitHubAPIError
from tests.conftest import FakeGitHubClient


def _authenticate(client: TestClient) -> None:
    login_res = client.get("/api/auth/login", follow_redirects=False)
    state = parse_qs(urlparse(login_res.headers["location"]).query)["state"][0]
    cb_res = client.get(
        f"/api/auth/callback?code=valid-code&state={state}",
        follow_redirects=False,
    )
    assert cb_res.status_code == 302


def test_repo_endpoints_require_auth(client: TestClient) -> None:
    assert client.get("/api/repos").status_code == 401
    res = client.post("/api/repos", json={"name": "unauth-repo"})
    assert res.status_code == 401


def test_create_repository_and_list_history(
    client: TestClient,
    fake_github: FakeGitHubClient,
) -> None:
    _authenticate(client)

    create_res = client.post(
        "/api/repos",
        json={
            "name": "automated-connector-demo",
            "description": "Created via connector",
            "visibility": "private",
            "auto_init": True,
            "gitignore_template": "Node.js",
            "license_template": "mit",
        },
    )
    assert create_res.status_code == 201
    body = create_res.json()
    repo = body["repository"]
    assert repo["name"] == "automated-connector-demo"
    assert repo["full_name"] == "octocat-test/automated-connector-demo"
    assert repo["private"] is True
    assert repo["auto_init"] is True
    assert repo["gitignore_template"] == "Node"
    assert repo["license_template"] == "mit"
    assert repo["html_url"] == "https://github.com/octocat-test/automated-connector-demo"
    assert repo["clone_url"] == "https://github.com/octocat-test/automated-connector-demo.git"
    assert "gho_super_secret_test_token_12345" not in create_res.text

    assert len(fake_github.created_calls) == 1
    assert fake_github.created_calls[0]["private"] is True
    assert fake_github.created_calls[0]["auto_init"] is True
    assert fake_github.created_calls[0]["gitignore_template"] == "Node"
    assert fake_github.created_calls[0]["license_template"] == "mit"

    list_res = client.get("/api/repos")
    assert list_res.status_code == 200
    history = list_res.json()
    assert len(history) == 1
    assert history[0]["name"] == "automated-connector-demo"


def test_create_repository_surfaces_github_api_error(
    client: TestClient,
    fake_github: FakeGitHubClient,
) -> None:
    _authenticate(client)
    fake_github.create_error = GitHubAPIError(
        "A repository with this name already exists on your GitHub account.",
        status_code=422,
    )

    res = client.post(
        "/api/repos",
        json={
            "name": "existing-repo",
            "visibility": "public",
            "auto_init": False,
        },
    )
    assert res.status_code == 422
    assert "already exists" in res.json()["detail"]
