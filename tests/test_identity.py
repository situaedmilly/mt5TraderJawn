from datetime import datetime, timedelta, timezone

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from app.core import identity


_PRIVATE_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
_PRIVATE_PEM = _PRIVATE_KEY.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption(),
).decode()
_PUBLIC_PEM = _PRIVATE_KEY.public_key().public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo,
).decode()


class Settings:
    auth_jwt_public_key = _PUBLIC_PEM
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
    return jwt.encode(claims, _PRIVATE_PEM, algorithm="RS256")


def credentials(value):
    return HTTPAuthorizationCredentials(scheme="Bearer", credentials=value)


def test_valid_token_resolves_verified_principal(monkeypatch):
    monkeypatch.setattr(identity, "get_settings", lambda: Settings())
    principal = identity.get_current_principal(credentials(token()))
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
    expired = token(exp=datetime.now(timezone.utc) - timedelta(seconds=1))
    with pytest.raises(HTTPException) as error:
        identity.get_current_principal(credentials(expired))
    assert error.value.status_code == 401


def test_wrong_audience_is_rejected(monkeypatch):
    monkeypatch.setattr(identity, "get_settings", lambda: Settings())
    with pytest.raises(HTTPException) as error:
        identity.get_current_principal(credentials(token(aud="other-service")))
    assert error.value.status_code == 401


def test_unconfigured_identity_verifier_returns_service_unavailable(monkeypatch):
    class Unconfigured:
        auth_jwt_public_key = None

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
