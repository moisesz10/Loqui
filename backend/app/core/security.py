from datetime import UTC, datetime, timedelta
from typing import Literal
from uuid import uuid4

import bcrypt
import jwt

from app.core.config import settings

BCRYPT_ROUNDS = 12
TokenType = Literal["access", "refresh"]


def _encode_pw(password: str) -> bytes:
    return password.encode("utf-8")[:72]


def hash_password(password: str) -> str:
    return bcrypt.hashpw(_encode_pw(password), bcrypt.gensalt(rounds=BCRYPT_ROUNDS)).decode("utf-8")


def verify_password(plain_password: str, password_hash: str) -> bool:
    if not password_hash:
        return False
    try:
        return bcrypt.checkpw(_encode_pw(plain_password), password_hash.encode("utf-8"))
    except ValueError:
        return False


_DUMMY_HASH = hash_password("loqui-timing-equalizer")


def dummy_verify_password() -> None:
    """Equaliza o tempo de resposta quando o usuário não existe (anti-enumeração)."""
    verify_password("invalid-password", _DUMMY_HASH)


def _create_token(
    user_id: str, username: str, token_version: int, token_type: TokenType, expires_delta: timedelta
) -> str:
    now = datetime.now(UTC)
    payload = {
        "sub": user_id,
        "username": username,
        "ver": int(token_version),
        "type": token_type,
        "iat": now,
        "exp": now + expires_delta,
        "jti": uuid4().hex,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_access_token(user_id: str, username: str, token_version: int = 0) -> str:
    return _create_token(
        user_id,
        username,
        token_version,
        "access",
        timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )


def create_refresh_token(user_id: str, username: str, token_version: int = 0) -> str:
    return _create_token(
        user_id,
        username,
        token_version,
        "refresh",
        timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    )


def decode_access_token(token: str, expected_type: TokenType = "access") -> dict:
    payload = jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM],
        options={"require": ["sub", "exp", "ver", "type"]},
    )
    if payload.get("type") != expected_type:
        raise jwt.InvalidTokenError("Tipo de token inválido.")
    return payload
