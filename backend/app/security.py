"""Cryptographic helpers for session signing, CSRF state, and token encryption."""

from __future__ import annotations

import base64
import hashlib
import hmac
import secrets

from cryptography.fernet import Fernet, InvalidToken


def _derive_fernet_key(secret: str) -> bytes:
    """Derive a URL-safe 32-byte Fernet key from the application session secret."""
    digest = hashlib.sha256(f"gh-connector-token-key:{secret}".encode("utf-8")).digest()
    return base64.urlsafe_b64encode(digest)


def _signing_key(secret: str) -> bytes:
    """Derive an HMAC signing key separate from the token encryption key."""
    return hashlib.sha256(f"gh-connector-cookie-sign:{secret}".encode("utf-8")).digest()


def encrypt_token(token: str, secret: str) -> str:
    """Encrypt an OAuth access token for storage at rest."""
    fernet = Fernet(_derive_fernet_key(secret))
    return fernet.encrypt(token.encode("utf-8")).decode("utf-8")


def decrypt_token(encrypted_token: str, secret: str) -> str | None:
    """Decrypt a stored OAuth access token; return None if invalid."""
    fernet = Fernet(_derive_fernet_key(secret))
    try:
        return fernet.decrypt(encrypted_token.encode("utf-8")).decode("utf-8")
    except InvalidToken:
        return None


def generate_random_token(nbytes: int = 32) -> str:
    """Generate a cryptographically random URL-safe token."""
    return secrets.token_urlsafe(nbytes)


def sign_value(value: str, secret: str) -> str:
    """Sign an arbitrary string value with HMAC-SHA256."""
    sig = hmac.new(
        _signing_key(secret),
        value.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    return f"{value}.{sig}"


def verify_signed_value(signed_value: str | None, secret: str) -> str | None:
    """Verify an HMAC-signed cookie value and return the original payload if valid."""
    if not signed_value or "." not in signed_value:
        return None
    value, provided_sig = signed_value.rsplit(".", 1)
    if not value or not provided_sig:
        return None
    expected_sig = hmac.new(
        _signing_key(secret),
        value.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    if not hmac.compare_digest(provided_sig, expected_sig):
        return None
    return value
