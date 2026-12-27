from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi import HTTPException

from app.core import identity
from app.core.config import get_settings


class Settings:
    auth_jwt_secret = "test-secret-that-is-at-least-thirty-two-bytes"
    auth_jwt_issuer = "https://identity.example.test"
    auth_jwt_audience = "ourself-trading-api"


def token(**overrides):
    now = datetime.now(timezone.utc)
    claims = {
        "sub": "operator-001",
        "role": "founder",
        "capabilities": ["proposal:read", "proposal:review", "goldmicro:write"],
        "iss": Settings.auth_jwt_issuer,
        "aud": Settings.auth_jwt_audience,
        "iat": now,
        "exp": now + timedelta(minutes=5),
    }
    claims.update(overrides)
    return jwt.encode(claims, Settings.auth_jwt_secret, algorithm="HS256")


def test_valid_token_resolves_verified_principal(monkeypatch):
    monkeypatch.setattr(identity, "get_settings", lambda: Settings())
    from fastapi.security import HTTPAuthorizationCredentials

    principal = identity.get_current_principal(
        HTTPAuthorizationCredentials(scheme="Bearer", credentials=token())
    )
    assert principal.subject == "operator-001"
    assert principal.role == "founder"
    assert "goldmicro:write" in principal.capabilities


def test_missing_token_fails_closed(monkeypatch):
    monkeypatch.setattr(identity, "get_settings", lambda: Settings())
    with pytest.raises(HTTPException) as error:
        identity.get_current_principal(None)
    assert error.value.status_code == 401


def test_expired_token_is_rejected(monkeypatch):
    monkeypatch.setattr(identity, "get_settings", lambda: Settings())
    with pytest.raises(HTTPException) as error:
        identity.get_current_principal(
            __import__("fastapi.security", fromlist=["HTTPAuthorizationCredentials"])
            .HTTPAuthorizationCredentials(scheme="Bearer", credentials=token(
                exp=datetime.now(timezone.utc) - timedelta(seconds=1)
            ))
        )
    assert error.value.status_code == 401


def test_unconfigured_identity_verifier_returns_service_unavailable(monkeypatch):
    class Unconfigured:
        auth_jwt_secret = None
    monkeypatch.setattr(identity, "get_settings", lambda: Unconfigured())
    with pytest.raises(HTTPException) as error:
        identity.get_current_principal(None)
    assert error.value.status_code == 503


def test_capability_is_not_inferred_from_role():
    principal = identity.OperatorPrincipal(
        subject="operator-002",
        role="founder",
        capabilities=frozenset({"proposal:read"}),
        issuer=Settings.auth_jwt_issuer,
    )
    dependency = identity.require_capability("proposal:review")
    with pytest.raises(HTTPException) as error:
        dependency(principal)
    assert error.value.status_code == 403
