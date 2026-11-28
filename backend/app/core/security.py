"""JWT token creation and validation."""
from datetime import datetime, timedelta, timezone
from enum import Enum
from uuid import UUID

import jwt
from jwt.exceptions import InvalidTokenError

from app.core.config import settings


class TokenType(str, Enum):
    """Token tipleri — access kısa ömürlü, refresh uzun ömürlü."""
    ACCESS = "access"
    REFRESH = "refresh"


def create_token(user_id: UUID, token_type: TokenType) -> str:
    """JWT token üretir."""
    now = datetime.now(timezone.utc)

    if token_type == TokenType.ACCESS:
        expire = now + timedelta(minutes=settings.jwt_access_token_expire_minutes)
    else:
        expire = now + timedelta(days=settings.jwt_refresh_token_expire_days)

    payload = {
        "sub": str(user_id),      # subject = user ID
        "type": token_type.value,
        "iat": now,                # issued at
        "exp": expire,             # expiration
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_token(token: str, expected_type: TokenType) -> UUID:
    """
    Token'ı doğrular ve user_id'yi döner.
    Hata durumunda InvalidTokenError fırlatır.
    """
    payload = jwt.decode(
        token,
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm],
    )

    if payload.get("type") != expected_type.value:
        raise InvalidTokenError(f"Expected {expected_type.value} token, got {payload.get('type')}")

    user_id_str = payload.get("sub")
    if not user_id_str:
        raise InvalidTokenError("Token missing 'sub' claim")

    return UUID(user_id_str)


def create_token_pair(user_id: UUID) -> tuple[str, str]:
    """Access ve refresh token'ı birlikte üret."""
    access = create_token(user_id, TokenType.ACCESS)
    refresh = create_token(user_id, TokenType.REFRESH)
    return access, refresh