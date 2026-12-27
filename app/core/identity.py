"""Verified operator identity and capability enforcement.

Tokens are issued by an external identity authority. This API verifies RS256
signatures with a public key only; it never holds the issuer's signing key.
"""
from dataclasses import dataclass
from typing import Callable

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import get_settings

_bearer = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class OperatorPrincipal:
    subject: str
    role: str
    capabilities: frozenset[str]
    issuer: str


def get_current_principal(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> OperatorPrincipal:
    settings = get_settings()
    public_key = settings.auth_jwt_public_key
    if not public_key or "BEGIN PUBLIC KEY" not in public_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Identity verification is not configured",
        )
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Bearer authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        claims = jwt.decode(
            credentials.credentials,
            public_key.replace("\\n", "\n"),
            algorithms=["RS256"],
            issuer=settings.auth_jwt_issuer,
            audience=settings.auth_jwt_audience,
            options={"require": ["exp", "iat", "sub", "iss", "aud"]},
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired identity token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from None

    subject = claims.get("sub")
    role = claims.get("role")
    capabilities = claims.get("capabilities")
    if (
        not isinstance(subject, str) or not subject.strip()
        or not isinstance(role, str) or not role.strip()
        or not isinstance(capabilities, list)
        or any(not isinstance(item, str) or not item.strip() for item in capabilities)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Identity token is missing required principal claims",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return OperatorPrincipal(
        subject=subject,
        role=role,
        capabilities=frozenset(capabilities),
        issuer=settings.auth_jwt_issuer,
    )


def require_capability(capability: str) -> Callable:
    def dependency(
        principal: OperatorPrincipal = Depends(get_current_principal),
    ) -> OperatorPrincipal:
        if capability not in principal.capabilities:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Missing required capability: {capability}",
            )
        return principal

    return dependency
