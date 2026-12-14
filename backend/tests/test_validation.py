"""Tests for repository input validation and security primitives."""

import pytest
from pydantic import ValidationError

from app.schemas import CreateRepoRequest, validate_github_repo_name
from app.security import decrypt_token, encrypt_token, sign_value, verify_signed_value


@pytest.mark.parametrize(
    "valid_name",
    ["my-repo", "repo_123", "project.v2", "A", "a-b_c.1"],
)
def test_valid_repo_names(valid_name: str) -> None:
    assert validate_github_repo_name(f"  {valid_name}  ") == valid_name


@pytest.mark.parametrize(
    "invalid_name",
    ["", "   ", ".", "..", ".hidden", "trailing.", "my-repo.git", "has space", "bad/slash", "a" * 101],
)
def test_invalid_repo_names(invalid_name: str) -> None:
    with pytest.raises(ValueError):
        validate_github_repo_name(invalid_name)


def test_create_repo_request_normalizes_templates() -> None:
    req = CreateRepoRequest(
        name="demo-api",
        description="  FastAPI service  ",
        visibility="private",
        auto_init=True,
        gitignore_template="Node.js",
        license_template="MIT",
    )
    assert req.name == "demo-api"
    assert req.description == "FastAPI service"
    assert req.visibility == "private"
    assert req.gitignore_template == "Node"
    assert req.license_template == "mit"


def test_create_repo_request_rejects_unknown_license() -> None:
    with pytest.raises(ValidationError):
        CreateRepoRequest(name="demo", license_template="WTFPL")


def test_token_encryption_and_cookie_signing_roundtrip() -> None:
    secret = "unit-test-secret-value-at-least-32-chars"
    raw_token = "gho_example_secret_token"
    encrypted = encrypt_token(raw_token, secret)
    assert encrypted != raw_token
    assert raw_token not in encrypted
    assert decrypt_token(encrypted, secret) == raw_token
    assert decrypt_token(encrypted, "wrong-secret-value") is None

    signed = sign_value("session-123", secret)
    assert verify_signed_value(signed, secret) == "session-123"
    assert verify_signed_value(signed + "tamper", secret) is None
