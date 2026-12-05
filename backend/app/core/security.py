import base64
import hashlib
import hmac
import secrets
import struct
import time
from datetime import UTC, datetime, timedelta
from typing import Literal
from urllib.parse import quote
from uuid import uuid4

import bcrypt
import jwt
from argon2 import PasswordHasher, Type
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

from app.core.config import settings

# OWASP-recommended Argon2id parameters (memory=64 MiB, time=3, parallelism=2)
_ARGON2 = PasswordHasher(
    time_cost=3,
    memory_cost=65536,
    parallelism=2,
    hash_len=32,
    salt_len=16,
    type=Type.ID,
)

TokenType = Literal["access", "refresh"]


def hash_password(password: str) -> str:
    """Armazena senhas usando Argon2id (resistente a GPU/ASIC e sem truncamento em 72 bytes)."""
    return _ARGON2.hash(password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Verifica senha contra Argon2id ou hash bcrypt legado ($2a$/$2b$) para migração transparente."""
    if not password_hash:
        return False
    if password_hash.startswith("$argon2"):
        try:
            return _ARGON2.verify(password_hash, plain_password)
        except (VerifyMismatchError, VerificationError, InvalidHashError):
            return False
    if password_hash.startswith(("$2a$", "$2b$", "$2y$")):
        try:
            return bcrypt.checkpw(plain_password.encode("utf-8")[:72], password_hash.encode("utf-8"))
        except ValueError:
            return False
    return False


def needs_rehash(password_hash: str) -> bool:
    """Indica se um hash legado (ex.: bcrypt) ou com parâmetros antigos deve ser atualizado para Argon2id."""
    if not password_hash.startswith("$argon2id$"):
        return True
    return _ARGON2.check_needs_rehash(password_hash)


_DUMMY_HASH = hash_password("loqui-timing-equalizer")


def dummy_verify_password() -> None:
    """Equaliza o tempo de resposta quando o usuário não existe (anti-enumeração)."""
    verify_password("invalid-password", _DUMMY_HASH)


def hash_opaque_token(raw_token: str) -> str:
    """Gera hash SHA-256 hex para persistir tokens opacos (ex.: recuperação de senha) sem texto puro."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


# --- WebRTC TURN Temporary Credentials (coturn REST API / HMAC-SHA1) ---
def generate_turn_credentials(user_id: str, secret: str, ttl_seconds: int = 3600) -> dict[str, str | int]:
    """Gera credenciais TURN temporárias (username=exp:user_id, credential=base64(HMAC-SHA1))."""
    expires_at = int(time.time()) + max(60, int(ttl_seconds))
    username = f"{expires_at}:{user_id}"
    digest = hmac.new(secret.encode("utf-8"), username.encode("utf-8"), hashlib.sha1).digest()
    credential = base64.b64encode(digest).decode("ascii")
    return {"username": username, "credential": credential, "ttl": max(60, int(ttl_seconds))}


# --- MFA TOTP (RFC 6238, SHA-1, 6 dígitos, passo 30s) ---
def generate_totp_secret() -> str:
    return base64.b32encode(secrets.token_bytes(20)).decode("ascii").rstrip("=")


def _normalize_b32(secret: str) -> bytes:
    clean = secret.strip().replace(" ", "").upper()
    pad = (-len(clean)) % 8
    return base64.b32decode(clean + ("=" * pad), casefold=True)


def generate_totp_code(secret: str, for_time: int | None = None, step: int = 30, digits: int = 6) -> str:
    ts = int(time.time() if for_time is None else for_time)
    counter = ts // step
    key = _normalize_b32(secret)
    digest = hmac.new(key, struct.pack(">Q", counter), hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    code_int = (struct.unpack(">I", digest[offset : offset + 4])[0] & 0x7FFFFFFF) % (10**digits)
    return f"{code_int:0{digits}d}"


def verify_totp_code(secret: str, code: str, window: int = 1, for_time: int | None = None) -> bool:
    clean = (code or "").strip().replace(" ", "")
    if not clean.isdigit() or len(clean) != 6:
        return False
    now_ts = int(time.time() if for_time is None else for_time)
    for drift in range(-window, window + 1):
        expected = generate_totp_code(secret, for_time=now_ts + drift * 30)
        if hmac.compare_digest(clean, expected):
            return True
    return False


def build_totp_uri(username: str, secret: str, issuer: str = "Loqui") -> str:
    label = quote(f"{issuer}:{username}")
    return f"otpauth://totp/{label}?secret={secret}&issuer={quote(issuer)}&algorithm=SHA1&digits=6&period=30"


# --- JWT Access & Refresh Tokens (com iss, aud, ver, type e jti obrigatórios) ---
def _create_token(
    user_id: str,
    username: str,
    token_version: int,
    token_type: TokenType,
    expires_delta: timedelta,
    jti: str | None = None,
) -> str:
    now = datetime.now(UTC)
    payload = {
        "sub": user_id,
        "username": username,
        "ver": int(token_version),
        "type": token_type,
        "iss": settings.JWT_ISSUER,
        "aud": settings.JWT_AUDIENCE,
        "iat": now,
        "exp": now + expires_delta,
        "jti": jti or uuid4().hex,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_access_token(
    user_id: str,
    username: str,
    token_version: int = 0,
    expires_delta: timedelta | None = None,
) -> str:
    return _create_token(
        user_id,
        username,
        token_version,
        "access",
        expires_delta if expires_delta is not None else timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )


def create_refresh_token(
    user_id: str,
    username: str,
    token_version: int = 0,
    jti: str | None = None,
    expires_delta: timedelta | None = None,
) -> str:
    return _create_token(
        user_id,
        username,
        token_version,
        "refresh",
        expires_delta if expires_delta is not None else timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        jti=jti,
    )


def decode_access_token(token: str, expected_type: TokenType = "access") -> dict:
    payload = jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM],
        issuer=settings.JWT_ISSUER,
        audience=settings.JWT_AUDIENCE,
        options={"require": ["sub", "exp", "ver", "type", "jti", "iss", "aud"]},
    )
    if payload.get("type") != expected_type:
        raise jwt.InvalidTokenError("Tipo de token inválido.")
    return payload
