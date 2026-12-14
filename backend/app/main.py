import asyncio
import hmac
import ipaddress
import json
import logging
import re
import secrets
import time
import uuid
from collections.abc import Callable
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Annotated, Literal
from urllib.parse import urlparse

import jwt
from fastapi import (
    Depends,
    FastAPI,
    File,
    HTTPException,
    Query,
    Request,
    Response,
    UploadFile,
    WebSocket,
    WebSocketDisconnect,
    status,
)
from fastapi import (
    Path as FastAPIPath,
)
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session, joinedload, selectinload

from app.core.config import settings
from app.core.database import Base, SessionLocal, engine, get_db
from app.core.email import email_service, mask_email_for_log
from app.core.rate_limit import rate_limiter
from app.core.security import (
    build_totp_uri,
    create_access_token,
    create_refresh_token,
    decode_access_token,
    dummy_verify_password,
    generate_totp_secret,
    generate_turn_credentials,
    hash_opaque_token,
    hash_password,
    needs_rehash,
    verify_password,
    verify_totp_code,
)
from app.core.storage import build_storage_backend, validate_stored_filename
from app.models import (
    ChannelModel,
    CommunityTopicModel,
    ConversationParticipantModel,
    FriendshipModel,
    InviteModel,
    MessageModel,
    PasswordResetTokenModel,
    RefreshSessionModel,
    ServerMemberModel,
    ServerModel,
    TopicReplyModel,
    TopicUpvoteModel,
    UploadModel,
    UserBlockModel,
    UserModel,
    UserPresenceModel,
)
from app.realtime import hub
from app.routers.dm import create_dm_router

if settings.DB_AUTO_CREATE:
    Base.metadata.create_all(bind=engine)
    # Migração leve apenas em dev/test para bancos locais já existentes (DDL estático, sem entrada de usuário)
    _existing_user_cols = {col["name"] for col in inspect(engine).get_columns("users")}
    _static_user_migrations = (
        ("token_version", text("ALTER TABLE users ADD COLUMN token_version INTEGER NOT NULL DEFAULT 0")),
        (
            "failed_login_attempts",
            text("ALTER TABLE users ADD COLUMN failed_login_attempts INTEGER NOT NULL DEFAULT 0"),
        ),
        ("locked_until", text("ALTER TABLE users ADD COLUMN locked_until TIMESTAMP")),
        ("mfa_enabled", text("ALTER TABLE users ADD COLUMN mfa_enabled BOOLEAN NOT NULL DEFAULT 0")),
        ("mfa_secret", text("ALTER TABLE users ADD COLUMN mfa_secret VARCHAR(64)")),
    )
    with engine.begin() as _conn:
        for _col_name, _ddl in _static_user_migrations:
            if _col_name not in _existing_user_cols:
                _conn.execute(_ddl)
        if inspect(engine).has_table("dm_messages"):
            _existing_dm_cols = {col["name"] for col in inspect(engine).get_columns("dm_messages")}
            if "client_message_id" not in _existing_dm_cols:
                _conn.execute(text("ALTER TABLE dm_messages ADD COLUMN client_message_id VARCHAR(64)"))

ACCESS_COOKIE_NAME = "loqui_access"
REFRESH_COOKIE_NAME = "loqui_refresh"
CSRF_COOKIE_NAME = "loqui_csrf"
CSRF_HEADER_NAME = "x-csrf-token"
_STATE_CHANGING_METHODS = {"POST", "PUT", "PATCH", "DELETE"}
_CSRF_EXEMPT_PATHS = {
    f"{settings.API_V1_STR}/auth/login",
    f"{settings.API_V1_STR}/auth/register",
    f"{settings.API_V1_STR}/auth/password-reset/request",
    f"{settings.API_V1_STR}/auth/password-reset/confirm",
}

if settings.SENTRY_DSN:
    try:
        import sentry_sdk

        sentry_sdk.init(
            dsn=settings.SENTRY_DSN,
            environment=settings.ENV,
            traces_sample_rate=0.1,
        )
    except Exception:
        logging.warning("[LOQUI OBSERVABILITY] Falha ao inicializar Sentry SDK.")

UPLOAD_DIR = Path("uploads")
storage_backend = build_storage_backend(UPLOAD_DIR)
ALLOWED_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".jfif", ".webp", ".gif"}
ALLOWED_IMAGE_MIMES = {
    ".png": {"image/png"},
    ".jpg": {"image/jpeg", "image/jpg", "image/pjpeg"},
    ".jpeg": {"image/jpeg", "image/jpg", "image/pjpeg"},
    ".jfif": {"image/jpeg", "image/jpg", "image/pjpeg"},
    ".webp": {"image/webp"},
    ".gif": {"image/gif"},
}
_EXT_TO_CONTENT_TYPE = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".jfif": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
}
_DANGEROUS_INNER_EXTS = {
    ".php",
    ".phtml",
    ".exe",
    ".dll",
    ".sh",
    ".bat",
    ".cmd",
    ".ps1",
    ".js",
    ".mjs",
    ".html",
    ".htm",
    ".svg",
    ".py",
    ".rb",
    ".pl",
    ".jsp",
    ".asp",
    ".aspx",
}
_FORBIDDEN_EXECUTABLE_SIGNATURES = (
    b"\x7fELF",  # Linux ELF binary
    b"MZ",  # Windows PE/EXE/DLL
    b"#!",  # Shell/Python script shebang
    b"<?php",  # PHP script
    b"<script",  # Inline JS/HTML
    b"<svg",  # Active SVG
)

@asynccontextmanager
async def _lifespan(_app: FastAPI):
    if settings.ENV != "test" and settings.REDIS_URL:
        await hub.start_redis_bridge(settings.REDIS_URL)
    try:
        yield
    finally:
        await hub.stop_redis_bridge()


app = FastAPI(
    title=settings.PROJECT_NAME,
    version="0.1.0",
    docs_url=None if settings.is_prod else "/docs",
    redoc_url=None if settings.is_prod else "/redoc",
    openapi_url=None if settings.is_prod else "/openapi.json",
    lifespan=_lifespan,
)

if settings.ALLOWED_HOSTS != ["*"]:
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.ALLOWED_HOSTS)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-CSRF-Token", "Idempotency-Key"],
)


def _extract_origin(url_value: str) -> str:
    parsed = urlparse(url_value.strip())
    if not parsed.scheme or not parsed.netloc:
        return ""
    return f"{parsed.scheme}://{parsed.netloc}".lower()


def _is_allowed_origin(origin: str, request: Request) -> bool:
    clean = origin.strip().lower().rstrip("/")
    allowed = {o.strip().lower().rstrip("/") for o in settings.CORS_ORIGINS}
    self_origin = f"{request.url.scheme}://{request.url.netloc}".lower().rstrip("/")
    allowed.add(self_origin)
    return clean in allowed


@app.middleware("http")
async def csrf_and_origin_guard(request: Request, call_next):
    """Proteção CSRF: valida Origin/Referer e Double-Submit Cookie (X-CSRF-Token) em mutações via cookie."""
    if request.method in _STATE_CHANGING_METHODS:
        origin = request.headers.get("origin")
        referer = request.headers.get("referer")
        if origin and not _is_allowed_origin(origin, request):
            return JSONResponse(status_code=403, content={"detail": "Origem da requisição não autorizada (CSRF)."})
        if not origin and referer:
            ref_origin = _extract_origin(referer)
            if not ref_origin or not _is_allowed_origin(ref_origin, request):
                return JSONResponse(
                    status_code=403, content={"detail": "Referer da requisição não autorizado (CSRF)."}
                )

        # Se a mutação depende de cookies de sessão (sem Authorization: Bearer explícito), exige Double-Submit CSRF
        has_bearer = (request.headers.get("authorization") or "").lower().startswith("bearer ")
        has_session_cookie = bool(
            request.cookies.get(ACCESS_COOKIE_NAME) or request.cookies.get(REFRESH_COOKIE_NAME)
        )
        if request.url.path not in _CSRF_EXEMPT_PATHS and has_session_cookie and not has_bearer:
            csrf_cookie = request.cookies.get(CSRF_COOKIE_NAME) or ""
            csrf_header = request.headers.get(CSRF_HEADER_NAME) or ""
            if not csrf_cookie or not csrf_header or not hmac.compare_digest(csrf_cookie, csrf_header):
                return JSONResponse(
                    status_code=403, content={"detail": "Token CSRF ausente ou inválido."}
                )

    return await call_next(request)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    response.headers.setdefault("Cache-Control", "no-store")
    if request.url.path not in ("/docs", "/redoc", "/openapi.json"):
        response.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
        )
    if settings.is_prod:
        response.headers.setdefault("Strict-Transport-Security", "max-age=63072000; includeSubDomains")
    return response


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Retorna apenas campos inválidos sem expor valores internos, tipos Python ou stack traces."""
    safe_errors = [
        {"field": ".".join(str(p) for p in err.get("loc", []) if p != "body"), "message": err.get("msg", "Valor inválido.")}
        for err in exc.errors()
    ]
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": "Parâmetros inválidos na requisição.", "errors": safe_errors},
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logging.error("[LOQUI UNHANDLED %s %s]: %s", request.method, request.url.path, exc, exc_info=True)
    return JSONResponse(status_code=500, content={"detail": "Erro interno no servidor."})


bearer = HTTPBearer(auto_error=False)

# Alias retrocompatível para limpeza em testes; implementação distribuída em app/core/rate_limit.py
_rate_hits = rate_limiter._hits


def _is_trusted_proxy(host: str) -> bool:
    if not host:
        return False
    try:
        ip_obj = ipaddress.ip_address(host)
    except ValueError:
        return False
    for entry in settings.TRUSTED_PROXIES:
        try:
            if "/" in entry and ip_obj in ipaddress.ip_network(entry, strict=False):
                return True
            if "/" not in entry and ip_obj == ipaddress.ip_address(entry):
                return True
        except ValueError:
            continue
    return False


def _is_valid_ip(candidate: str) -> bool:
    try:
        ipaddress.ip_address(candidate)
        return True
    except ValueError:
        return False


def get_client_ip(request: Request) -> str:
    """Extrai IP real do cliente apenas quando atrás de proxy confiável (anti-spoofing)."""
    direct_host = request.client.host if request.client else ""
    if not _is_trusted_proxy(direct_host):
        return direct_host or "unknown"

    cf_ip = (request.headers.get("cf-connecting-ip") or "").strip()
    if cf_ip and _is_valid_ip(cf_ip):
        return cf_ip

    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        hops = [p.strip() for p in forwarded.split(",") if p.strip()]
        for hop in reversed(hops):
            if _is_valid_ip(hop) and not _is_trusted_proxy(hop):
                return hop
        if hops and _is_valid_ip(hops[-1]):
            return hops[-1]

    real_ip = (request.headers.get("x-real-ip") or "").strip()
    if real_ip and _is_valid_ip(real_ip):
        return real_ip

    return direct_host or "unknown"


def _check_rate_limit(key: str, max_attempts: int, window_seconds: int) -> None:
    rate_limiter.check(key, max_attempts, window_seconds)


def _check_auth_rate_limit(request: Request, scope: str, account_key: str | None = None) -> None:
    ip = get_client_ip(request)
    _check_rate_limit(f"{scope}:ip:{ip}", settings.AUTH_RATE_LIMIT_MAX, settings.AUTH_RATE_LIMIT_WINDOW_SECONDS)
    if account_key:
        _check_rate_limit(
            f"{scope}:acct:{account_key}",
            settings.AUTH_RATE_LIMIT_MAX,
            settings.AUTH_RATE_LIMIT_WINDOW_SECONDS,
        )


def _check_write_rate_limit(request: Request, scope: str, user_id: str) -> None:
    _check_rate_limit(
        f"write:{scope}:{user_id}:{get_client_ip(request)}",
        settings.API_WRITE_RATE_LIMIT_MAX,
        settings.AUTH_RATE_LIMIT_WINDOW_SECONDS,
    )


def _as_utc(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=UTC)


def _mask_email(email: str) -> str:
    """Mascara e-mails em logs para evitar exposição de PII."""
    return mask_email_for_log(email)


def _default_reset_dispatcher(email: str, raw_token: str) -> None:
    email_service.send_password_reset(email, raw_token)


password_reset_dispatcher: Callable[[str, str], None] = _default_reset_dispatcher


def _revoke_all_user_sessions(db: Session, user: UserModel) -> None:
    """Incrementa token_version e revoga todos os refresh tokens persistidos do usuário."""
    user.token_version = (user.token_version or 0) + 1
    db.add(user)
    db.query(RefreshSessionModel).filter(
        RefreshSessionModel.user_id == user.id,
        RefreshSessionModel.revoked.is_(False),
    ).update({"revoked": True}, synchronize_session=False)


def _set_auth_cookies(response: Response, user: UserModel, db: Session) -> tuple[str, str, str]:
    ver = user.token_version or 0
    refresh_jti = uuid.uuid4().hex
    refresh_exp = datetime.now(UTC) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    db.add(RefreshSessionModel(jti=refresh_jti, user_id=user.id, expires_at=refresh_exp, revoked=False))
    db.commit()

    access = create_access_token(user.id, user.username, token_version=ver)
    refresh = create_refresh_token(user.id, user.username, token_version=ver, jti=refresh_jti)
    csrf_token = secrets.token_urlsafe(32)
    common = dict(httponly=True, secure=settings.COOKIE_SECURE, samesite=settings.COOKIE_SAMESITE)
    response.set_cookie(
        ACCESS_COOKIE_NAME, access, max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60, path="/", **common
    )
    response.set_cookie(
        REFRESH_COOKIE_NAME,
        refresh,
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
        path=f"{settings.API_V1_STR}/auth",
        **common,
    )
    response.set_cookie(
        CSRF_COOKIE_NAME,
        csrf_token,
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
        path="/",
        httponly=False,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
    )
    return access, refresh, refresh_jti


def _clear_auth_cookies(response: Response) -> None:
    response.delete_cookie(ACCESS_COOKIE_NAME, path="/")
    response.delete_cookie(REFRESH_COOKIE_NAME, path=f"{settings.API_V1_STR}/auth")
    response.delete_cookie(CSRF_COOKIE_NAME, path="/")


def _ensure_channel_access(db: Session, channel_id: str, user_id: str) -> set[str]:
    """Valida se o usuário tem permissão para ler/escrever no canal ou DM e retorna os user_ids autorizados."""
    if channel_id.startswith("dm_"):
        parts = channel_id.split("_")
        # Exige estritamente o formato canônico dm_<userA>_<userB> com destinatário existente (anti-IDOR)
        if len(parts) == 3 and parts[1] and parts[2] and parts[1] != parts[2] and user_id in (parts[1], parts[2]):
            peer_id = parts[2] if user_id == parts[1] else parts[1]
            peer_exists = db.query(UserModel.id).filter(UserModel.id == peer_id).first()
            if peer_exists:
                return {parts[1], parts[2]}
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acesso negado a esta conversa direta.")

    channel = db.query(ChannelModel).filter(ChannelModel.id == channel_id).first()
    if not channel:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Canal não encontrado.")

    members = (
        db.query(ServerMemberModel.user_id)
        .filter(ServerMemberModel.server_id == channel.server_id)
        .all()
    )
    member_ids = {m[0] for m in members}
    if user_id not in member_ids:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Você não tem acesso a este canal.")
    return member_ids


def _serialize_user(u: UserModel, *, include_private: bool = False) -> dict:
    """Serializa apenas dados públicos por padrão; evita exposição excessiva (email, MFA, hashes, lockout)."""
    data = {
        "id": u.id,
        "username": u.username,
        "displayName": u.display_name,
        "avatarUrl": u.avatar_url,
        "status": "online" if u.id in hub.user_sockets else u.status,
        "customStatus": u.custom_status,
        "bio": u.bio,
        "bannerColor": u.banner_color,
        "role": u.role,
        "isAdmin": u.role in ("founder", "admin"),
        "createdAt": u.created_at.isoformat() if u.created_at else None,
        "isMuted": False,
        "isDeafened": False,
        "isSpeaking": False,
    }
    if include_private:
        data["email"] = u.email
        data["mfaEnabled"] = bool(u.mfa_enabled)
    return data


def _serialize_message(m: MessageModel) -> dict:
    return {
        "id": m.id,
        "channelId": m.channel_id,
        "author": _serialize_user(m.author),
        "content": m.content,
        "imageUrl": m.image_url,
        "edited": m.edited,
        "createdAt": m.created_at.isoformat(),
    }


def _serialize_topic(t: CommunityTopicModel) -> dict:
    return {
        "id": t.id,
        "title": t.title,
        "content": t.content,
        "tag": t.tag,
        "pinned": t.pinned,
        "author": _serialize_user(t.author),
        "createdAt": t.created_at.strftime("%d/%m %H:%M"),
        "upvotes": [u.user_id for u in t.upvotes],
        "replies": [
            {
                "id": r.id,
                "author": _serialize_user(r.author),
                "content": r.content,
                "createdAt": r.created_at.strftime("%d/%m %H:%M"),
            }
            for r in t.replies
        ],
    }


def _serialize_server(s: ServerModel) -> dict:
    return {
        "id": s.id,
        "name": s.name,
        "iconInitials": s.icon_initials,
        "ownerId": s.owner_id,
        "channels": [
            {
                "id": c.id,
                "name": c.name,
                "type": c.type,
                "topic": c.topic,
                "connectedUsers": list(hub.voice_rooms.get(c.id, {}).values()) if c.type == "voice" else [],
            }
            for c in s.channels
        ],
        "members": [{**_serialize_user(m.user), "serverRole": m.role} for m in s.members if m.user],
    }


def get_current_user(
    request: Request,
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> UserModel:
    raw_token = (creds.credentials if creds and creds.credentials else None) or request.cookies.get(
        ACCESS_COOKIE_NAME
    )
    if not raw_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Não autenticado.")
    try:
        payload = decode_access_token(raw_token, expected_type="access")
    except jwt.PyJWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido ou expirado.")

    user = db.query(UserModel).filter(UserModel.id == payload["sub"]).first()
    if not user or payload.get("ver") != (user.token_version or 0):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Sessão expirada ou revogada.")
    return user


_SAFE_UPLOAD_URL_RE = re.compile(r"^/api/v1/uploads/[a-f0-9]{32}\.(png|jpg|jpeg|webp|gif)$")
_SAFE_AVATAR_URL_RE = re.compile(
    r"^(/loqui-logo\.svg|/api/v1/uploads/[a-f0-9]{32}\.(png|jpg|jpeg|webp|gif))$"
)


def _normalize_internal_upload_url(value: str) -> str:
    """Normaliza URLs do próprio host da API para o caminho relativo /api/v1/uploads/..."""
    clean = value.strip()
    if clean.startswith(("http://", "https://")):
        parsed = urlparse(clean)
        host = (parsed.hostname or "").lower()
        allowed_hosts = {h.lower() for h in settings.ALLOWED_HOSTS if h != "*"}
        host_ok = not allowed_hosts or host in allowed_hosts or host in {"localhost", "127.0.0.1", "api.loquichat.com.br"}
        if host_ok and _SAFE_UPLOAD_URL_RE.match(parsed.path):
            return parsed.path
    return clean


_SAFE_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

SafeId = Annotated[str, FastAPIPath(min_length=1, max_length=80, pattern=r"^[A-Za-z0-9_-]+$")]
SafeInviteCode = Annotated[str, FastAPIPath(min_length=4, max_length=32, pattern=r"^[A-Za-z0-9_-]+$")]


class SafeBaseModel(BaseModel):
    @field_validator("*", mode="before")
    @classmethod
    def reject_null_bytes(cls, v):
        if isinstance(v, str) and "\x00" in v:
            raise ValueError("Caracteres nulos não são permitidos.")
        return v


# --- Schemas ---
class RegisterRequest(SafeBaseModel):
    username: str = Field(min_length=2, max_length=64)
    displayName: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def validate_email_format(cls, v: str) -> str:
        clean = v.strip().lower()
        if not _SAFE_EMAIL_RE.match(clean):
            raise ValueError("Formato de e-mail inválido.")
        return clean

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        if not any(c.isalpha() for c in v) or not any(c.isdigit() for c in v):
            raise ValueError("A senha deve conter letras e números.")
        return v


class LoginRequest(SafeBaseModel):
    identifier: str = Field(min_length=1, max_length=255)
    password: str = Field(min_length=1, max_length=128)
    totpCode: str | None = Field(default=None, min_length=6, max_length=10)


class PasswordResetRequestSchema(SafeBaseModel):
    email: str = Field(min_length=5, max_length=255)

    @field_validator("email")
    @classmethod
    def validate_email_format(cls, v: str) -> str:
        clean = v.strip().lower()
        if not _SAFE_EMAIL_RE.match(clean):
            raise ValueError("Formato de e-mail inválido.")
        return clean


class PasswordResetConfirmSchema(SafeBaseModel):
    token: str = Field(min_length=16, max_length=256)
    newPassword: str = Field(min_length=8, max_length=128)

    @field_validator("newPassword")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        if not any(c.isalpha() for c in v) or not any(c.isdigit() for c in v):
            raise ValueError("A senha deve conter letras e números.")
        return v


class PasswordChangeSchema(SafeBaseModel):
    currentPassword: str = Field(min_length=1, max_length=128)
    newPassword: str = Field(min_length=8, max_length=128)

    @field_validator("newPassword")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        if not any(c.isalpha() for c in v) or not any(c.isdigit() for c in v):
            raise ValueError("A senha deve conter letras e números.")
        return v


class MfaVerifySchema(SafeBaseModel):
    code: str = Field(min_length=6, max_length=10)


class MfaDisableSchema(SafeBaseModel):
    password: str = Field(min_length=1, max_length=128)
    code: str = Field(min_length=6, max_length=10)


class ServerUpdateRequest(SafeBaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    iconInitials: str | None = Field(default=None, min_length=1, max_length=4)


class ServerMemberRoleUpdateRequest(SafeBaseModel):
    role: Literal["moderator", "member"]


class ChannelUpdateRequest(SafeBaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    topic: str | None = Field(default=None, max_length=255)


_SAFE_HEX_COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


class ProfileUpdateRequest(SafeBaseModel):
    displayName: str | None = Field(default=None, max_length=100)
    customStatus: str | None = Field(default=None, max_length=160)
    bio: str | None = Field(default=None, max_length=500)
    bannerColor: str | None = Field(default=None, max_length=7)
    avatarUrl: str | None = Field(default=None, max_length=200)
    status: Literal["online", "idle", "dnd", "offline"] | None = None

    @field_validator("bannerColor")
    @classmethod
    def validate_banner_color(cls, v: str | None) -> str | None:
        if v is None or v == "":
            return None
        if not _SAFE_HEX_COLOR_RE.match(v):
            raise ValueError("Cor do banner deve estar no formato hexadecimal #RRGGBB.")
        return v

    @field_validator("avatarUrl")
    @classmethod
    def validate_avatar_url(cls, v: str | None) -> str | None:
        if v is None or v == "":
            return None
        normalized = _normalize_internal_upload_url(v)
        if not _SAFE_AVATAR_URL_RE.match(normalized):
            raise ValueError("URL de avatar inválida. Use o upload oficial de imagem.")
        return normalized


class ServerCreateRequest(SafeBaseModel):
    name: str = Field(min_length=2, max_length=100)


class ChannelCreateRequest(SafeBaseModel):
    name: str = Field(min_length=1, max_length=100)
    type: Literal["text", "voice"] = "text"
    topic: str = Field(default="", max_length=255)


class MessageCreateRequest(SafeBaseModel):
    content: str = Field(default="", max_length=4000)
    imageUrl: str | None = Field(default=None, max_length=200)

    @field_validator("imageUrl")
    @classmethod
    def validate_image_url(cls, v: str | None) -> str | None:
        if v is None or v == "":
            return None
        if not _SAFE_UPLOAD_URL_RE.match(v):
            raise ValueError("URL de imagem inválida. Envie a imagem pelo endpoint /api/v1/uploads.")
        return v


class MessageEditRequest(SafeBaseModel):
    content: str = Field(min_length=1, max_length=4000)


class FriendAddRequest(SafeBaseModel):
    username: str = Field(min_length=2, max_length=64)


class TopicCreateRequest(SafeBaseModel):
    title: str = Field(min_length=2, max_length=200)
    content: str = Field(min_length=1, max_length=8000)
    tag: str | None = Field(default=None, max_length=60)


class TopicReplyRequest(SafeBaseModel):
    content: str = Field(min_length=1, max_length=4000)


# --- Health & Readiness ---
@app.get("/health")
def health():
    return {"status": "ok", "service": "loqui-api", "env": settings.ENV}


@app.get("/ready")
def readiness(db: Session = Depends(get_db)):
    """Readiness probe: verifica conectividade real com o banco (e Redis, se configurado)."""
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        return JSONResponse(status_code=503, content={"status": "unavailable", "database": "error"})
    redis_status = rate_limiter.ping_redis()
    if redis_status is False and settings.RATE_LIMIT_FAIL_CLOSED:
        return JSONResponse(
            status_code=503,
            content={"status": "unavailable", "database": "ok", "redis": "error"},
        )
    return {
        "status": "ready",
        "database": "ok",
        "redis": "disabled" if redis_status is None else ("ok" if redis_status else "degraded"),
        "realtime": hub.get_stats(),
    }


@app.get(f"{settings.API_V1_STR}/voice/ice-servers")
def get_voice_ice_servers(current_user: UserModel = Depends(get_current_user)):
    """Retorna servidores STUN e credenciais TURN efêmeras sem expor segredos permanentes ao cliente."""
    ice_servers: list[dict] = [{"urls": url} for url in settings.STUN_URLS]
    if settings.TURN_URLS and settings.TURN_SECRET:
        creds = generate_turn_credentials(current_user.id, settings.TURN_SECRET, settings.TURN_TTL_SECONDS)
        ice_servers.append(
            {
                "urls": settings.TURN_URLS,
                "username": creds["username"],
                "credential": creds["credential"],
            }
        )
        return {"iceServers": ice_servers, "turnConfigured": True, "ttl": creds["ttl"]}

    if settings.METERED_TURN_DOMAIN and settings.METERED_API_KEY:
        import urllib.parse
        import urllib.request

        clean_domain = settings.METERED_TURN_DOMAIN.strip().removeprefix("https://").removeprefix("http://").strip("/")
        if clean_domain and "/" not in clean_domain and re.fullmatch(r"[A-Za-z0-9.-]+", clean_domain):
            query = urllib.parse.urlencode({"apiKey": settings.METERED_API_KEY.strip()})
            url = f"https://{clean_domain}/api/v1/turn/credentials?{query}"
            try:
                req = urllib.request.Request(url, headers={"Accept": "application/json"}, method="GET")
                with urllib.request.urlopen(req, timeout=5) as resp:  # nosec B310 - HTTPS domínio validado
                    payload = json.loads(resp.read().decode("utf-8"))
                if isinstance(payload, list) and payload:
                    valid_servers = [
                        item for item in payload if isinstance(item, dict) and item.get("urls")
                    ]
                    if valid_servers:
                        return {
                            "iceServers": valid_servers,
                            "turnConfigured": True,
                            "ttl": settings.TURN_TTL_SECONDS,
                        }
            except Exception as exc:
                logging.warning("[LOQUI VOICE] Falha ao buscar credenciais TURN no Metered: %s", type(exc).__name__)

    return {"iceServers": ice_servers, "turnConfigured": False, "ttl": 0}


# --- Auth ---
@app.post(f"{settings.API_V1_STR}/auth/register")
def register(req: RegisterRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    _check_auth_rate_limit(request, "register")
    clean_user = "".join(c for c in req.username.lower() if c.isalnum() or c == "_")
    clean_email = req.email.strip().lower()
    if len(clean_user) < 2:
        raise HTTPException(status_code=400, detail="Nome de usuário inválido.")

    existing = (
        db.query(UserModel)
        .filter((UserModel.username == clean_user) | (UserModel.email == clean_email))
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="Usuário ou e-mail já cadastrado.")

    user = UserModel(
        username=clean_user,
        email=clean_email,
        display_name=req.displayName.strip(),
        password_hash=hash_password(req.password),
    )
    db.add(user)
    db.flush()

    # Cria servidor inicial pessoal para o novo usuário
    srv = ServerModel(name="Meu Servidor", icon_initials="MS", owner_id=user.id)
    db.add(srv)
    db.flush()
    db.add(ServerMemberModel(server_id=srv.id, user_id=user.id, role="owner"))
    db.add(ChannelModel(server_id=srv.id, name="geral", type="text", topic="Canal principal"))
    db.add(ChannelModel(server_id=srv.id, name="Sala de Voz", type="voice", topic="Sala de áudio"))
    db.commit()
    db.refresh(user)

    token, _, _ = _set_auth_cookies(response, user, db)
    return {"accessToken": token, "user": _serialize_user(user, include_private=True)}


@app.post(f"{settings.API_V1_STR}/auth/login")
def login(req: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    ident = req.identifier.strip().lower().lstrip("@")
    _check_auth_rate_limit(request, "login", account_key=ident)
    user = (
        db.query(UserModel)
        .filter((UserModel.username == ident) | (UserModel.email == ident))
        .first()
    )
    if not user:
        dummy_verify_password()
        raise HTTPException(status_code=401, detail="Usuário ou senha incorretos.")

    now = datetime.now(UTC)
    locked_until = _as_utc(user.locked_until)
    if locked_until and locked_until > now:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Conta temporariamente bloqueada por excesso de tentativas. Tente novamente mais tarde.",
        )

    if not verify_password(req.password, user.password_hash):
        user.failed_login_attempts = (user.failed_login_attempts or 0) + 1
        if user.failed_login_attempts >= settings.MAX_FAILED_LOGIN_ATTEMPTS:
            user.locked_until = now + timedelta(minutes=settings.ACCOUNT_LOCKOUT_MINUTES)
            db.commit()
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Conta temporariamente bloqueada por excesso de tentativas. Tente novamente mais tarde.",
            )
        db.commit()
        raise HTTPException(status_code=401, detail="Usuário ou senha incorretos.")

    if user.mfa_enabled:
        if not req.totpCode or not user.mfa_secret or not verify_totp_code(user.mfa_secret, req.totpCode):
            user.failed_login_attempts = (user.failed_login_attempts or 0) + 1
            if user.failed_login_attempts >= settings.MAX_FAILED_LOGIN_ATTEMPTS:
                user.locked_until = now + timedelta(minutes=settings.ACCOUNT_LOCKOUT_MINUTES)
            db.commit()
            raise HTTPException(status_code=401, detail="Código MFA (2FA) obrigatório ou inválido.")

    # Migração transparente de hash legado (ex.: bcrypt -> Argon2id) e reset de lockout
    if needs_rehash(user.password_hash):
        user.password_hash = hash_password(req.password)
    user.failed_login_attempts = 0
    user.locked_until = None
    db.add(user)

    token, _, _ = _set_auth_cookies(response, user, db)
    return {"accessToken": token, "user": _serialize_user(user, include_private=True)}


@app.post(f"{settings.API_V1_STR}/auth/refresh")
async def refresh_session(request: Request, response: Response, db: Session = Depends(get_db)):
    _check_auth_rate_limit(request, "refresh")
    refresh_token = request.cookies.get(REFRESH_COOKIE_NAME)
    if not refresh_token:
        raise HTTPException(status_code=401, detail="Sessão expirada.")
    try:
        payload = decode_access_token(refresh_token, expected_type="refresh")
    except jwt.PyJWTError:
        _clear_auth_cookies(response)
        raise HTTPException(status_code=401, detail="Sessão expirada.")

    user = db.query(UserModel).filter(UserModel.id == payload["sub"]).first()
    if not user or payload.get("ver") != (user.token_version or 0):
        _clear_auth_cookies(response)
        raise HTTPException(status_code=401, detail="Sessão expirada.")

    jti = payload.get("jti")
    session_row = (
        db.query(RefreshSessionModel)
        .filter(RefreshSessionModel.jti == jti, RefreshSessionModel.user_id == user.id)
        .first()
    )
    now = datetime.now(UTC)
    if not session_row:
        _clear_auth_cookies(response)
        raise HTTPException(status_code=401, detail="Sessão expirada.")

    # Detecção de reutilização (replay) de refresh token já rotacionado/revogado -> revoga toda a família de sessões
    if session_row.revoked:
        _revoke_all_user_sessions(db, user)
        db.commit()
        await hub.disconnect_user(user.id, code=4401, reason="Refresh token reuse detected")
        _clear_auth_cookies(response)
        raise HTTPException(status_code=401, detail="Reutilização de token detectada. Faça login novamente.")

    session_exp = _as_utc(session_row.expires_at)
    if not session_exp or session_exp <= now:
        session_row.revoked = True
        db.commit()
        _clear_auth_cookies(response)
        raise HTTPException(status_code=401, detail="Sessão expirada.")

    # Rotação segura: invalida o refresh token atual e emite um novo par
    session_row.revoked = True
    token, _, new_jti = _set_auth_cookies(response, user, db)
    session_row.replaced_by_jti = new_jti
    db.commit()
    return {"accessToken": token, "user": _serialize_user(user, include_private=True)}


@app.post(f"{settings.API_V1_STR}/auth/logout")
async def logout(
    response: Response,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Revoga todas as sessões ativas (HTTP, Refresh e WebSockets abertos) e limpa cookies."""
    _revoke_all_user_sessions(db, current_user)
    db.commit()
    await hub.disconnect_user(current_user.id, code=4401, reason="Logged out")
    _clear_auth_cookies(response)
    return {"loggedOut": True}


@app.post(f"{settings.API_V1_STR}/auth/password-reset/request")
def request_password_reset(
    req: PasswordResetRequestSchema,
    request: Request,
    db: Session = Depends(get_db),
):
    """Política segura de recuperação: resposta genérica anti-enumeração, token opaco 256-bit com hash SHA-256 e TTL curto."""
    _check_auth_rate_limit(request, "pwd_reset_req", account_key=req.email)
    user = db.query(UserModel).filter(UserModel.email == req.email).first()
    if not user:
        dummy_verify_password()
        return {"message": "Se o e-mail estiver cadastrado, enviaremos instruções de recuperação."}

    # Invalida tokens anteriores não utilizados do usuário
    db.query(PasswordResetTokenModel).filter(
        PasswordResetTokenModel.user_id == user.id,
        PasswordResetTokenModel.used.is_(False),
    ).update({"used": True}, synchronize_session=False)

    raw_token = secrets.token_urlsafe(32)
    expires_at = datetime.now(UTC) + timedelta(minutes=settings.PASSWORD_RESET_EXPIRE_MINUTES)
    db.add(
        PasswordResetTokenModel(
            user_id=user.id,
            token_hash=hash_opaque_token(raw_token),
            expires_at=expires_at,
            used=False,
        )
    )
    db.commit()
    password_reset_dispatcher(user.email, raw_token)
    return {"message": "Se o e-mail estiver cadastrado, enviaremos instruções de recuperação."}


@app.post(f"{settings.API_V1_STR}/auth/password-reset/confirm")
async def confirm_password_reset(
    req: PasswordResetConfirmSchema,
    request: Request,
    db: Session = Depends(get_db),
):
    """Confirma recuperação com token de uso único, atualiza hash para Argon2id e revoga todas as sessões anteriores."""
    _check_auth_rate_limit(request, "pwd_reset_confirm")
    token_hash = hash_opaque_token(req.token)
    reset_row = (
        db.query(PasswordResetTokenModel)
        .filter(PasswordResetTokenModel.token_hash == token_hash)
        .first()
    )
    now = datetime.now(UTC)
    expires_at = _as_utc(reset_row.expires_at) if reset_row else None
    if not reset_row or reset_row.used or not expires_at or expires_at <= now:
        raise HTTPException(status_code=400, detail="Token de recuperação inválido ou expirado.")

    user = db.query(UserModel).filter(UserModel.id == reset_row.user_id).first()
    if not user:
        raise HTTPException(status_code=400, detail="Token de recuperação inválido ou expirado.")

    reset_row.used = True
    user.password_hash = hash_password(req.newPassword)
    user.failed_login_attempts = 0
    user.locked_until = None
    _revoke_all_user_sessions(db, user)
    db.commit()
    await hub.disconnect_user(user.id, code=4401, reason="Password reset")
    return {"passwordReset": True}


@app.post(f"{settings.API_V1_STR}/auth/password/change")
async def change_password(
    req: PasswordChangeSchema,
    request: Request,
    response: Response,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _check_auth_rate_limit(request, "pwd_change", account_key=current_user.id)
    if not verify_password(req.currentPassword, current_user.password_hash):
        raise HTTPException(status_code=401, detail="Senha atual incorreta.")

    current_user.password_hash = hash_password(req.newPassword)
    _revoke_all_user_sessions(db, current_user)
    token, _, _ = _set_auth_cookies(response, current_user, db)
    await hub.disconnect_user(current_user.id, code=4401, reason="Password changed")
    return {"passwordChanged": True, "accessToken": token}


@app.post(f"{settings.API_V1_STR}/auth/mfa/setup")
def mfa_setup(
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.mfa_enabled:
        raise HTTPException(status_code=400, detail="MFA já está ativado nesta conta.")
    secret = generate_totp_secret()
    current_user.mfa_secret = secret
    db.add(current_user)
    db.commit()
    return {"secret": secret, "otpauthUri": build_totp_uri(current_user.username, secret)}


@app.post(f"{settings.API_V1_STR}/auth/mfa/enable")
def mfa_enable(
    req: MfaVerifySchema,
    request: Request,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _check_auth_rate_limit(request, "mfa_enable", account_key=current_user.id)
    if not current_user.mfa_secret:
        raise HTTPException(status_code=400, detail="Inicie a configuração do MFA antes de ativar.")
    if not verify_totp_code(current_user.mfa_secret, req.code):
        raise HTTPException(status_code=400, detail="Código MFA inválido.")
    current_user.mfa_enabled = True
    db.add(current_user)
    db.commit()
    return {"mfaEnabled": True}


@app.post(f"{settings.API_V1_STR}/auth/mfa/disable")
def mfa_disable(
    req: MfaDisableSchema,
    request: Request,
    response: Response,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _check_auth_rate_limit(request, "mfa_disable", account_key=current_user.id)
    if not current_user.mfa_enabled or not current_user.mfa_secret:
        raise HTTPException(status_code=400, detail="MFA não está ativado.")
    if not verify_password(req.password, current_user.password_hash) or not verify_totp_code(
        current_user.mfa_secret, req.code
    ):
        raise HTTPException(status_code=401, detail="Senha ou código MFA inválido.")
    current_user.mfa_enabled = False
    current_user.mfa_secret = None
    _revoke_all_user_sessions(db, current_user)
    token, _, _ = _set_auth_cookies(response, current_user, db)
    return {"mfaEnabled": False, "accessToken": token}


class AccountDeleteSchema(SafeBaseModel):
    password: str = Field(min_length=1, max_length=128)


@app.delete(f"{settings.API_V1_STR}/auth/account")
async def delete_account(
    req: AccountDeleteSchema,
    request: Request,
    response: Response,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Exclusão definitiva de conta e dados pessoais (LGPD), exigindo confirmação de senha."""
    _check_auth_rate_limit(request, "account_delete", account_key=current_user.id)
    if not verify_password(req.password, current_user.password_hash):
        raise HTTPException(status_code=401, detail="Senha incorreta.")

    user_id = current_user.id
    # Remove arquivos enviados pelo usuário do storage (local ou S3/R2)
    uploads = db.query(UploadModel.filename).filter(UploadModel.owner_id == user_id).all()
    for (fname,) in uploads:
        storage_backend.delete(fname)

    await hub.disconnect_user(user_id, code=4401, reason="Account deleted")
    db.delete(current_user)
    db.commit()
    _clear_auth_cookies(response)
    return {"deleted": True}


@app.get(f"{settings.API_V1_STR}/auth/me")
def me(current_user: UserModel = Depends(get_current_user)):
    return _serialize_user(current_user, include_private=True)


@app.patch(f"{settings.API_V1_STR}/auth/profile")
def update_profile(
    req: ProfileUpdateRequest,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if req.displayName is not None:
        current_user.display_name = req.displayName.strip() or current_user.display_name
    if req.customStatus is not None:
        current_user.custom_status = req.customStatus.strip()
    if req.bio is not None:
        current_user.bio = req.bio.strip()
    if req.bannerColor is not None:
        current_user.banner_color = req.bannerColor
    if req.avatarUrl is not None:
        current_user.avatar_url = req.avatarUrl
    if req.status is not None:
        current_user.status = req.status
    db.commit()
    db.refresh(current_user)
    return _serialize_user(current_user, include_private=True)


@app.get(f"{settings.API_V1_STR}/users/{{user_id}}")
def get_public_user_profile(
    user_id: SafeId,
    request: Request,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rate_limiter.check(
        f"user_profile:{current_user.id}:{get_client_ip(request)}",
        settings.API_WRITE_RATE_LIMIT_MAX * 2,
        settings.AUTH_RATE_LIMIT_WINDOW_SECONDS,
    )
    target = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")

    my_servers = {
        row[0]
        for row in db.query(ServerMemberModel.server_id).filter(ServerMemberModel.user_id == current_user.id).all()
    }
    target_servers = {
        row[0]
        for row in db.query(ServerMemberModel.server_id).filter(ServerMemberModel.user_id == target.id).all()
    }
    mutual_servers = len(my_servers & target_servers)

    f_out = (
        db.query(FriendshipModel.id)
        .filter(FriendshipModel.user_id == current_user.id, FriendshipModel.friend_id == target.id)
        .first()
    )
    f_in = (
        db.query(FriendshipModel.id)
        .filter(FriendshipModel.user_id == target.id, FriendshipModel.friend_id == current_user.id)
        .first()
    )
    friendship_status = "none"
    if f_out and f_in:
        friendship_status = "accepted"
    elif f_out:
        friendship_status = "outgoing"
    elif f_in:
        friendship_status = "incoming"

    return {
        **_serialize_user(target, include_private=(target.id == current_user.id)),
        "mutualServersCount": mutual_servers,
        "friendshipStatus": friendship_status,
    }


# --- Servers, Channels & Real Invites ---
@app.get(f"{settings.API_V1_STR}/servers")
def list_servers(current_user: UserModel = Depends(get_current_user), db: Session = Depends(get_db)):
    memberships = db.query(ServerMemberModel.server_id).filter(ServerMemberModel.user_id == current_user.id).all()
    server_ids = [m[0] for m in memberships]
    servers = (
        db.query(ServerModel)
        .options(
            selectinload(ServerModel.channels),
            selectinload(ServerModel.members).joinedload(ServerMemberModel.user),
        )
        .filter(ServerModel.id.in_(server_ids))
        .all()
        if server_ids
        else []
    )
    return [_serialize_server(s) for s in servers]


@app.get(f"{settings.API_V1_STR}/servers/discover")
def discover_servers(
    q: str = Query(default="", max_length=80),
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Lista e busca servidores existentes por nome para descoberta e entrada rápida."""
    my_server_ids = {
        m[0]
        for m in db.query(ServerMemberModel.server_id)
        .filter(ServerMemberModel.user_id == current_user.id)
        .all()
    }
    query = db.query(ServerModel).options(
        selectinload(ServerModel.members),
        selectinload(ServerModel.channels),
    )
    term = q.strip()
    if term:
        query = query.filter(ServerModel.name.ilike(f"%{term}%"))
    servers = query.order_by(ServerModel.created_at.desc()).limit(30).all()
    return [
        {
            "id": s.id,
            "name": s.name,
            "iconInitials": s.icon_initials,
            "memberCount": len(s.members),
            "channelCount": len(s.channels),
            "isMember": s.id in my_server_ids,
        }
        for s in servers
    ]


@app.post(f"{settings.API_V1_STR}/servers/{{server_id}}/join")
def join_server(
    server_id: SafeId,
    request: Request,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _check_write_rate_limit(request, "server_join", current_user.id)
    srv = db.query(ServerModel).filter(ServerModel.id == server_id).first()
    if not srv:
        raise HTTPException(status_code=404, detail="Servidor não encontrado.")

    exists = (
        db.query(ServerMemberModel)
        .filter(
            ServerMemberModel.server_id == srv.id,
            ServerMemberModel.user_id == current_user.id,
        )
        .first()
    )
    if not exists:
        db.add(ServerMemberModel(server_id=srv.id, user_id=current_user.id, role="member"))
        db.commit()

    srv_full = (
        db.query(ServerModel)
        .options(
            selectinload(ServerModel.channels),
            selectinload(ServerModel.members).joinedload(ServerMemberModel.user),
        )
        .filter(ServerModel.id == srv.id)
        .first()
    )
    return _serialize_server(srv_full)


@app.post(f"{settings.API_V1_STR}/servers", status_code=201)
def create_server(
    req: ServerCreateRequest,
    request: Request,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _check_write_rate_limit(request, "server", current_user.id)
    name = req.name.strip()
    initials = "".join(w[0] for w in name.split()[:2]).upper() or name[:2].upper()
    srv = ServerModel(name=name, icon_initials=initials, owner_id=current_user.id)
    db.add(srv)
    db.flush()
    db.add(ServerMemberModel(server_id=srv.id, user_id=current_user.id, role="owner"))
    db.add(ChannelModel(server_id=srv.id, name="geral", type="text", topic="Canal principal"))
    db.add(ChannelModel(server_id=srv.id, name="Sala de Voz", type="voice", topic="Sala de voz"))
    db.commit()
    db.refresh(srv)
    return _serialize_server(srv)


@app.post(f"{settings.API_V1_STR}/servers/{{server_id}}/channels", status_code=201)
async def create_channel(
    server_id: SafeId,
    req: ChannelCreateRequest,
    request: Request,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _check_write_rate_limit(request, "channel", current_user.id)
    member = (
        db.query(ServerMemberModel)
        .filter(ServerMemberModel.server_id == server_id, ServerMemberModel.user_id == current_user.id)
        .first()
    )
    if not member:
        raise HTTPException(status_code=403, detail="Você não faz parte deste servidor.")
    if member.role not in ("owner", "moderator"):
        raise HTTPException(status_code=403, detail="Apenas donos ou moderadores podem criar canais.")

    ch = ChannelModel(
        server_id=server_id,
        name=req.name.strip(),
        type="voice" if req.type == "voice" else "text",
        topic=req.topic.strip(),
    )
    db.add(ch)
    db.commit()
    db.refresh(ch)
    payload = {"id": ch.id, "name": ch.name, "type": ch.type, "topic": ch.topic, "connectedUsers": []}
    member_ids = {
        m[0]
        for m in db.query(ServerMemberModel.user_id)
        .filter(ServerMemberModel.server_id == server_id)
        .all()
    }
    await hub.send_to_users(
        member_ids,
        {"type": "channel:created", "serverId": server_id, "channel": payload},
    )
    return payload


@app.patch(f"{settings.API_V1_STR}/servers/{{server_id}}")
async def update_server(
    server_id: SafeId,
    req: ServerUpdateRequest,
    request: Request,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _check_write_rate_limit(request, "server", current_user.id)
    member = (
        db.query(ServerMemberModel)
        .filter(ServerMemberModel.server_id == server_id, ServerMemberModel.user_id == current_user.id)
        .first()
    )
    if not member or member.role not in ("owner", "moderator"):
        raise HTTPException(status_code=403, detail="Apenas donos ou moderadores podem editar este servidor.")

    srv = (
        db.query(ServerModel)
        .options(
            selectinload(ServerModel.channels),
            selectinload(ServerModel.members).joinedload(ServerMemberModel.user),
        )
        .filter(ServerModel.id == server_id)
        .first()
    )
    if not srv:
        raise HTTPException(status_code=404, detail="Servidor não encontrado.")

    if req.name is not None and req.name.strip():
        srv.name = req.name.strip()
        if req.iconInitials is None:
            srv.icon_initials = "".join(w[0] for w in srv.name.split()[:2]).upper() or srv.name[:2].upper()
    if req.iconInitials is not None and req.iconInitials.strip():
        srv.icon_initials = req.iconInitials.strip().upper()[:4]

    db.commit()
    db.refresh(srv)
    serialized = _serialize_server(srv)
    member_ids = {m.user_id for m in srv.members}
    await hub.send_to_users(member_ids, {"type": "server:updated", "server": serialized})
    return serialized


@app.delete(f"{settings.API_V1_STR}/servers/{{server_id}}")
async def delete_server(
    server_id: SafeId,
    request: Request,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _check_write_rate_limit(request, "server_delete", current_user.id)
    srv = (
        db.query(ServerModel)
        .options(selectinload(ServerModel.members))
        .filter(ServerModel.id == server_id)
        .first()
    )
    if not srv:
        raise HTTPException(status_code=404, detail="Servidor não encontrado.")
    if srv.owner_id != current_user.id and current_user.role not in ("founder", "admin"):
        raise HTTPException(status_code=403, detail="Apenas o dono pode excluir o servidor.")

    member_ids = {m.user_id for m in srv.members}
    db.delete(srv)
    db.commit()
    await hub.send_to_users(member_ids, {"type": "server:deleted", "serverId": server_id})
    return {"deleted": True, "serverId": server_id}


@app.post(f"{settings.API_V1_STR}/servers/{{server_id}}/leave")
async def leave_server(
    server_id: SafeId,
    request: Request,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _check_write_rate_limit(request, "server_leave", current_user.id)
    srv = db.query(ServerModel).filter(ServerModel.id == server_id).first()
    if not srv:
        raise HTTPException(status_code=404, detail="Servidor não encontrado.")
    if srv.owner_id == current_user.id:
        raise HTTPException(
            status_code=400,
            detail="O dono não pode sair do próprio servidor. Exclua o servidor nas configurações.",
        )

    membership = (
        db.query(ServerMemberModel)
        .filter(ServerMemberModel.server_id == server_id, ServerMemberModel.user_id == current_user.id)
        .first()
    )
    if not membership:
        raise HTTPException(status_code=404, detail="Você não faz parte deste servidor.")
    db.delete(membership)
    db.commit()
    return {"left": True, "serverId": server_id}


@app.patch(f"{settings.API_V1_STR}/servers/{{server_id}}/members/{{member_id}}")
async def update_server_member_role(
    server_id: SafeId,
    member_id: SafeId,
    req: ServerMemberRoleUpdateRequest,
    request: Request,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _check_write_rate_limit(request, "server_member_role", current_user.id)
    srv = (
        db.query(ServerModel)
        .options(
            selectinload(ServerModel.channels),
            selectinload(ServerModel.members).joinedload(ServerMemberModel.user),
        )
        .filter(ServerModel.id == server_id)
        .first()
    )
    if not srv:
        raise HTTPException(status_code=404, detail="Servidor não encontrado.")
    if srv.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Apenas o dono do servidor pode alterar cargos.")
    if member_id == srv.owner_id:
        raise HTTPException(status_code=400, detail="Não é possível alterar o cargo do dono.")

    target_member = next((m for m in srv.members if m.user_id == member_id), None)
    if not target_member:
        raise HTTPException(status_code=404, detail="Membro não encontrado neste servidor.")

    target_member.role = req.role
    db.commit()
    db.refresh(srv)
    serialized = _serialize_server(srv)
    await hub.send_to_users({m.user_id for m in srv.members}, {"type": "server:updated", "server": serialized})
    return serialized


@app.delete(f"{settings.API_V1_STR}/servers/{{server_id}}/members/{{member_id}}")
async def kick_server_member(
    server_id: SafeId,
    member_id: SafeId,
    request: Request,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _check_write_rate_limit(request, "server_member_kick", current_user.id)
    srv = (
        db.query(ServerModel)
        .options(
            selectinload(ServerModel.channels),
            selectinload(ServerModel.members).joinedload(ServerMemberModel.user),
        )
        .filter(ServerModel.id == server_id)
        .first()
    )
    if not srv:
        raise HTTPException(status_code=404, detail="Servidor não encontrado.")
    actor = next((m for m in srv.members if m.user_id == current_user.id), None)
    if not actor or actor.role not in ("owner", "moderator"):
        raise HTTPException(status_code=403, detail="Sem permissão para remover membros.")
    if member_id == srv.owner_id:
        raise HTTPException(status_code=400, detail="Não é possível remover o dono do servidor.")

    target_member = next((m for m in srv.members if m.user_id == member_id), None)
    if not target_member:
        raise HTTPException(status_code=404, detail="Membro não encontrado neste servidor.")
    if actor.role == "moderator" and target_member.role != "member":
        raise HTTPException(status_code=403, detail="Moderadores só podem remover membros comuns.")

    db.delete(target_member)
    db.commit()
    db.refresh(srv)
    serialized = _serialize_server(srv)
    await hub.send_to_user(member_id, {"type": "server:deleted", "serverId": server_id})
    await hub.send_to_users({m.user_id for m in srv.members}, {"type": "server:updated", "server": serialized})
    return serialized


@app.patch(f"{settings.API_V1_STR}/channels/{{channel_id}}")
async def update_channel(
    channel_id: SafeId,
    req: ChannelUpdateRequest,
    request: Request,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _check_write_rate_limit(request, "channel", current_user.id)
    ch = db.query(ChannelModel).filter(ChannelModel.id == channel_id).first()
    if not ch:
        raise HTTPException(status_code=404, detail="Canal não encontrado.")

    member = (
        db.query(ServerMemberModel)
        .filter(ServerMemberModel.server_id == ch.server_id, ServerMemberModel.user_id == current_user.id)
        .first()
    )
    if not member or member.role not in ("owner", "moderator"):
        raise HTTPException(status_code=403, detail="Apenas donos ou moderadores podem editar canais.")

    if req.name is not None and req.name.strip():
        ch.name = req.name.strip()
    if req.topic is not None:
        ch.topic = req.topic.strip()
    db.commit()
    db.refresh(ch)

    payload = {
        "id": ch.id,
        "name": ch.name,
        "type": ch.type,
        "topic": ch.topic,
        "connectedUsers": list(hub.voice_rooms.get(ch.id, {}).values()) if ch.type == "voice" else [],
    }
    member_ids = {
        m[0]
        for m in db.query(ServerMemberModel.user_id)
        .filter(ServerMemberModel.server_id == ch.server_id)
        .all()
    }
    await hub.send_to_users(
        member_ids,
        {"type": "channel:updated", "serverId": ch.server_id, "channel": payload},
    )
    return payload


@app.delete(f"{settings.API_V1_STR}/channels/{{channel_id}}")
async def delete_channel(
    channel_id: SafeId,
    request: Request,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _check_write_rate_limit(request, "channel_delete", current_user.id)
    ch = db.query(ChannelModel).filter(ChannelModel.id == channel_id).first()
    if not ch:
        raise HTTPException(status_code=404, detail="Canal não encontrado.")

    member = (
        db.query(ServerMemberModel)
        .filter(ServerMemberModel.server_id == ch.server_id, ServerMemberModel.user_id == current_user.id)
        .first()
    )
    if not member or member.role not in ("owner", "moderator"):
        raise HTTPException(status_code=403, detail="Apenas donos ou moderadores podem excluir canais.")

    total_channels = db.query(ChannelModel).filter(ChannelModel.server_id == ch.server_id).count()
    if total_channels <= 1:
        raise HTTPException(status_code=400, detail="O servidor precisa manter pelo menos 1 canal.")

    server_id = ch.server_id
    db.delete(ch)
    db.commit()
    member_ids = {
        m[0]
        for m in db.query(ServerMemberModel.user_id)
        .filter(ServerMemberModel.server_id == server_id)
        .all()
    }
    await hub.send_to_users(
        member_ids,
        {"type": "channel:deleted", "serverId": server_id, "channelId": channel_id},
    )
    return {"deleted": True, "serverId": server_id, "channelId": channel_id}


@app.post(f"{settings.API_V1_STR}/servers/{{server_id}}/invites", status_code=201)
def create_invite(
    server_id: SafeId,
    request: Request,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _check_write_rate_limit(request, "invite_create", current_user.id)
    member = (
        db.query(ServerMemberModel)
        .filter(ServerMemberModel.server_id == server_id, ServerMemberModel.user_id == current_user.id)
        .first()
    )
    if not member:
        raise HTTPException(status_code=403, detail="Sem permissão para criar convite neste servidor.")
    if member.role not in ("owner", "moderator"):
        raise HTTPException(status_code=403, detail="Apenas donos ou moderadores podem gerar convites.")

    code = secrets.token_urlsafe(6)
    invite = InviteModel(code=code, server_id=server_id, created_by=current_user.id)
    db.add(invite)
    db.commit()
    return {"code": code, "serverId": server_id}


@app.post(f"{settings.API_V1_STR}/invites/{{code}}/join")
def join_by_invite(
    code: SafeInviteCode,
    request: Request,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _check_rate_limit(
        f"invite:{get_client_ip(request)}",
        settings.INVITE_RATE_LIMIT_MAX,
        settings.AUTH_RATE_LIMIT_WINDOW_SECONDS,
    )
    invite = db.query(InviteModel).filter(InviteModel.code == code).first()
    if not invite or (invite.max_uses > 0 and invite.uses >= invite.max_uses):
        raise HTTPException(status_code=404, detail="Convite inválido ou expirado.")

    exists = (
        db.query(ServerMemberModel)
        .filter(
            ServerMemberModel.server_id == invite.server_id,
            ServerMemberModel.user_id == current_user.id,
        )
        .first()
    )
    if not exists:
        db.add(ServerMemberModel(server_id=invite.server_id, user_id=current_user.id, role="member"))
        invite.uses += 1
        db.commit()

    srv = db.query(ServerModel).filter(ServerModel.id == invite.server_id).first()
    return _serialize_server(srv)


# --- Messages & Media Uploads ---
def _validate_image_magic_bytes(header: bytes, ext: str) -> bool:
    if ext == ".png":
        return header.startswith(b"\x89PNG\r\n\x1a\n")
    if ext in {".jpg", ".jpeg", ".jfif"}:
        return header.startswith(b"\xff\xd8\xff")
    if ext == ".gif":
        return header.startswith((b"GIF87a", b"GIF89a"))
    if ext == ".webp":
        return len(header) >= 12 and header[:4] == b"RIFF" and header[8:12] == b"WEBP"
    return False


@app.post(f"{settings.API_V1_STR}/uploads")
async def upload_image(
    request: Request,
    file: UploadFile = File(...),
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _check_rate_limit(
        f"upload:{current_user.id}:{get_client_ip(request)}",
        settings.UPLOAD_RATE_LIMIT_MAX,
        settings.AUTH_RATE_LIMIT_WINDOW_SECONDS,
    )
    raw_name = Path(file.filename or "").name
    ext = Path(raw_name).suffix.lower()
    inner_suffixes = [s.lower() for s in Path(raw_name).suffixes[:-1]]
    # Permite nomes legítimos com pontos (ex.: "WhatsApp Image 2026-12-11 at 20.48.10.jpeg"),
    # mas bloqueia dupla extensão executável/script (ex.: shell.php.png)
    if not ext or ext not in ALLOWED_IMAGE_EXTS or any(s in _DANGEROUS_INNER_EXTS for s in inner_suffixes):
        raise HTTPException(status_code=400, detail="Envie apenas imagens PNG, JPG, WEBP ou GIF.")

    content_type = (file.content_type or "").split(";")[0].strip().lower()
    if content_type and content_type != "application/octet-stream" and content_type not in ALLOWED_IMAGE_MIMES[ext]:
        raise HTTPException(status_code=400, detail="Tipo MIME inválido para a extensão informada.")

    data = await file.read(settings.MAX_UPLOAD_BYTES + 1)
    if not data or len(data) > settings.MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Imagem vazia ou acima do limite de 10MB.")

    head_lower = data[:512].lstrip().lower()
    if any(head_lower.startswith(sig.lower()) for sig in _FORBIDDEN_EXECUTABLE_SIGNATURES):
        raise HTTPException(status_code=400, detail="Arquivo executável ou script não permitido.")
    if not _validate_image_magic_bytes(data[:16], ext):
        raise HTTPException(status_code=400, detail="Conteúdo da imagem não corresponde à extensão.")

    stored_ext = ".jpg" if ext == ".jfif" else ext
    filename = f"{uuid.uuid4().hex}{stored_ext}"
    mime_out = _EXT_TO_CONTENT_TYPE.get(stored_ext, "application/octet-stream")
    storage_backend.save(filename, data, mime_out)
    db.add(UploadModel(filename=filename, owner_id=current_user.id))
    db.commit()
    return {"url": f"{settings.API_V1_STR}/uploads/{filename}"}


def _can_access_upload(db: Session, filename: str, user: UserModel) -> bool:
    """Autorização por propriedade/contexto (anti-IDOR) para arquivos enviados."""
    if user.role in ("founder", "admin"):
        return True
    upload_row = db.query(UploadModel).filter(UploadModel.filename == filename).first()
    if upload_row and upload_row.owner_id == user.id:
        return True

    media_url = f"{settings.API_V1_STR}/uploads/{filename}"
    # Avatares são visíveis para usuários autenticados (suporta URL relativa ou absoluta)
    if db.query(UserModel.id).filter(UserModel.avatar_url.endswith(media_url)).first():
        return True

    # Mídia anexada a mensagem só é acessível a quem tem permissão no respectivo canal/DM
    msgs = db.query(MessageModel.channel_id).filter(MessageModel.image_url.endswith(media_url)).all()
    for (ch_id,) in msgs:
        try:
            _ensure_channel_access(db, ch_id, user.id)
            return True
        except HTTPException:
            continue
    return False


@app.get(f"{settings.API_V1_STR}/uploads/{{filename}}")
def get_uploaded_image(
    filename: str,
    request: Request,
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
):
    try:
        safe_name = validate_stored_filename(filename)
    except ValueError:
        raise HTTPException(status_code=400, detail="Nome de arquivo inválido.")

    media_url = f"{settings.API_V1_STR}/uploads/{safe_name}"
    is_public_avatar = bool(db.query(UserModel.id).filter(UserModel.avatar_url.endswith(media_url)).first())
    if not is_public_avatar:
        current_user = get_current_user(request, creds, db)
        if not _can_access_upload(db, safe_name, current_user):
            raise HTTPException(status_code=403, detail="Sem permissão para acessar este arquivo.")

    cache_header = "public, max-age=86400" if is_public_avatar else "private, max-age=300"

    # Suporta tanto LocalStorage quanto S3/Cloudflare R2 com controle de acesso no servidor
    active_dir = getattr(storage_backend, "base_dir", UPLOAD_DIR)
    target = (active_dir / safe_name).resolve()
    if settings.STORAGE_PROVIDER == "local" and target.is_file() and target.is_relative_to(active_dir.resolve()):
        return FileResponse(
            path=str(target),
            headers={
                "X-Content-Type-Options": "nosniff",
                "Content-Security-Policy": "default-src 'none'",
                "Cache-Control": cache_header,
            },
        )

    payload = storage_backend.read(safe_name)
    if payload is None:
        raise HTTPException(status_code=404, detail="Arquivo não encontrado.")
    ext = Path(safe_name).suffix.lower()
    return Response(
        content=payload,
        media_type=_EXT_TO_CONTENT_TYPE.get(ext, "application/octet-stream"),
        headers={
            "X-Content-Type-Options": "nosniff",
            "Content-Security-Policy": "default-src 'none'",
            "Cache-Control": cache_header,
        },
    )


@app.get(f"{settings.API_V1_STR}/channels/{{channel_id}}/messages")
def list_messages(
    channel_id: SafeId,
    limit: int = Query(50, ge=1, le=200),
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _ensure_channel_access(db, channel_id, current_user.id)
    msgs = (
        db.query(MessageModel)
        .options(joinedload(MessageModel.author))
        .filter(MessageModel.channel_id == channel_id)
        .order_by(MessageModel.created_at.desc())
        .limit(limit)
        .all()
    )
    return [_serialize_message(m) for m in reversed(msgs)]


@app.post(f"{settings.API_V1_STR}/channels/{{channel_id}}/messages", status_code=201)
async def create_message(
    channel_id: SafeId,
    req: MessageCreateRequest,
    request: Request,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _check_write_rate_limit(request, "message", current_user.id)
    allowed_users = _ensure_channel_access(db, channel_id, current_user.id)
    if not req.content.strip() and not req.imageUrl:
        raise HTTPException(status_code=400, detail="Mensagem vazia.")

    msg = MessageModel(
        channel_id=channel_id,
        author_id=current_user.id,
        content=req.content.strip(),
        image_url=req.imageUrl,
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)

    serialized = _serialize_message(msg)
    await hub.send_to_users(allowed_users, {"type": "message:created", "message": serialized})
    return serialized


@app.patch(f"{settings.API_V1_STR}/messages/{{message_id}}")
async def edit_message(
    message_id: SafeId,
    req: MessageEditRequest,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    msg = db.query(MessageModel).filter(MessageModel.id == message_id).first()
    if not msg:
        raise HTTPException(status_code=404, detail="Mensagem não encontrada.")
    if msg.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Você só pode editar suas próprias mensagens.")

    allowed_users = _ensure_channel_access(db, msg.channel_id, current_user.id)
    msg.content = req.content.strip()
    msg.edited = True
    db.commit()
    db.refresh(msg)
    serialized = _serialize_message(msg)
    await hub.send_to_users(allowed_users, {"type": "message:updated", "message": serialized})
    return serialized


@app.delete(f"{settings.API_V1_STR}/messages/{{message_id}}")
async def delete_message(
    message_id: SafeId,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    msg = db.query(MessageModel).filter(MessageModel.id == message_id).first()
    if not msg:
        raise HTTPException(status_code=404, detail="Mensagem não encontrada.")
    if msg.author_id != current_user.id and current_user.role not in ("founder", "admin"):
        raise HTTPException(status_code=403, detail="Sem permissão para excluir esta mensagem.")

    ch_id = msg.channel_id
    allowed_users = _ensure_channel_access(db, ch_id, current_user.id)
    db.delete(msg)
    db.commit()
    await hub.send_to_users(
        allowed_users, {"type": "message:deleted", "channelId": ch_id, "messageId": message_id}
    )
    return {"deleted": True}


# --- Friends & Direct Messages ---
def _serialize_friend_contact(u: UserModel, friendship_status: str = "accepted", direction: str | None = None) -> dict:
    payload = {
        "id": u.id,
        "name": u.display_name,
        "username": u.username,
        "avatar": u.avatar_url,
        "status": "online" if u.id in hub.user_sockets else "offline",
        "activity": u.custom_status or "No Loqui",
        "friendshipStatus": friendship_status,
    }
    if direction:
        payload["direction"] = direction
    return payload


@app.get(f"{settings.API_V1_STR}/friends")
def list_friends(current_user: UserModel = Depends(get_current_user), db: Session = Depends(get_db)):
    outgoing_rows = (
        db.query(FriendshipModel)
        .options(joinedload(FriendshipModel.friend))
        .filter(FriendshipModel.user_id == current_user.id)
        .all()
    )
    incoming_ids = {
        r[0]
        for r in db.query(FriendshipModel.user_id)
        .filter(FriendshipModel.friend_id == current_user.id)
        .all()
    }
    # Retorna amizades mútuas (aceitas)
    return [
        _serialize_friend_contact(r.friend, "accepted")
        for r in outgoing_rows
        if r.friend and r.friend_id in incoming_ids
    ]


@app.get(f"{settings.API_V1_STR}/friends/requests")
def list_friend_requests(current_user: UserModel = Depends(get_current_user), db: Session = Depends(get_db)):
    outgoing_rows = (
        db.query(FriendshipModel)
        .options(joinedload(FriendshipModel.friend))
        .filter(FriendshipModel.user_id == current_user.id)
        .all()
    )
    outgoing_ids = {r.friend_id for r in outgoing_rows}

    incoming_rows = (
        db.query(FriendshipModel)
        .filter(FriendshipModel.friend_id == current_user.id)
        .all()
    )
    incoming_ids = {r.user_id for r in incoming_rows}

    pending_incoming_ids = [uid for uid in incoming_ids if uid not in outgoing_ids]
    incoming_users = (
        db.query(UserModel).filter(UserModel.id.in_(pending_incoming_ids)).all()
        if pending_incoming_ids
        else []
    )
    return {
        "incoming": [_serialize_friend_contact(u, "pending", "incoming") for u in incoming_users],
        "outgoing": [
            _serialize_friend_contact(r.friend, "pending", "outgoing")
            for r in outgoing_rows
            if r.friend and r.friend_id not in incoming_ids
        ],
    }


@app.post(f"{settings.API_V1_STR}/friends", status_code=201)
async def add_friend(
    req: FriendAddRequest,
    request: Request,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _check_write_rate_limit(request, "friend", current_user.id)
    clean = req.username.strip().lower().lstrip("@")
    target = db.query(UserModel).filter(UserModel.username == clean).first()
    if not target or target.id == current_user.id:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")

    exists = (
        db.query(FriendshipModel)
        .filter(FriendshipModel.user_id == current_user.id, FriendshipModel.friend_id == target.id)
        .first()
    )
    if not exists:
        db.add(FriendshipModel(user_id=current_user.id, friend_id=target.id))
        db.commit()

    reverse_exists = (
        db.query(FriendshipModel)
        .filter(FriendshipModel.user_id == target.id, FriendshipModel.friend_id == current_user.id)
        .first()
    )
    if reverse_exists:
        await hub.send_to_user(
            target.id,
            {"type": "friend:accepted", "friend": _serialize_friend_contact(current_user, "accepted")},
        )
        return _serialize_friend_contact(target, "accepted")

    await hub.send_to_user(
        target.id,
        {"type": "friend:request", "friend": _serialize_friend_contact(current_user, "pending", "incoming")},
    )
    return _serialize_friend_contact(target, "pending", "outgoing")


@app.post(f"{settings.API_V1_STR}/friends/{{friend_id}}/accept")
async def accept_friend(
    friend_id: SafeId,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    target = db.query(UserModel).filter(UserModel.id == friend_id).first()
    if not target or target.id == current_user.id:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")

    incoming = (
        db.query(FriendshipModel)
        .filter(FriendshipModel.user_id == target.id, FriendshipModel.friend_id == current_user.id)
        .first()
    )
    if not incoming:
        raise HTTPException(status_code=404, detail="Solicitação de amizade não encontrada.")

    exists = (
        db.query(FriendshipModel)
        .filter(FriendshipModel.user_id == current_user.id, FriendshipModel.friend_id == target.id)
        .first()
    )
    if not exists:
        db.add(FriendshipModel(user_id=current_user.id, friend_id=target.id))
        db.commit()

    await hub.send_to_user(
        target.id,
        {"type": "friend:accepted", "friend": _serialize_friend_contact(current_user, "accepted")},
    )
    return _serialize_friend_contact(target, "accepted")


@app.delete(f"{settings.API_V1_STR}/friends/{{friend_id}}")
async def remove_friend(
    friend_id: SafeId,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    db.query(FriendshipModel).filter(
        (
            (FriendshipModel.user_id == current_user.id) & (FriendshipModel.friend_id == friend_id)
        )
        | (
            (FriendshipModel.user_id == friend_id) & (FriendshipModel.friend_id == current_user.id)
        )
    ).delete(synchronize_session=False)
    db.commit()
    await hub.send_to_user(friend_id, {"type": "friend:removed", "friendId": current_user.id})
    return {"removed": True}


@app.get(f"{settings.API_V1_STR}/dms")
def list_dm_conversations(current_user: UserModel = Depends(get_current_user), db: Session = Depends(get_db)):
    """Lista todos os usuários com quem o usuário atual já trocou mensagens diretas."""
    dm_channels = (
        db.query(MessageModel.channel_id)
        .filter(MessageModel.channel_id.like("dm_%"))
        .distinct()
        .all()
    )
    partner_ids: set[str] = set()
    for (ch_id,) in dm_channels:
        parts = ch_id.split("_")
        if len(parts) == 3 and current_user.id in (parts[1], parts[2]):
            partner_id = parts[2] if current_user.id == parts[1] else parts[1]
            if partner_id and partner_id != current_user.id:
                partner_ids.add(partner_id)
    if not partner_ids:
        return []
    users = db.query(UserModel).filter(UserModel.id.in_(partner_ids)).all()
    return [_serialize_friend_contact(u, "accepted") for u in users]


# --- Community Topics ---
@app.get(f"{settings.API_V1_STR}/community/topics")
def list_topics(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    topics = (
        db.query(CommunityTopicModel)
        .options(
            joinedload(CommunityTopicModel.author),
            selectinload(CommunityTopicModel.upvotes),
            selectinload(CommunityTopicModel.replies).joinedload(TopicReplyModel.author),
        )
        .order_by(CommunityTopicModel.pinned.desc(), CommunityTopicModel.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [_serialize_topic(t) for t in topics]


@app.post(f"{settings.API_V1_STR}/community/topics", status_code=201)
async def create_topic(
    req: TopicCreateRequest,
    request: Request,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _check_write_rate_limit(request, "topic", current_user.id)
    topic = CommunityTopicModel(
        author_id=current_user.id,
        title=req.title.strip(),
        content=req.content.strip(),
        tag=req.tag.strip() if req.tag and req.tag.strip() else None,
    )
    db.add(topic)
    db.flush()
    db.add(TopicUpvoteModel(topic_id=topic.id, user_id=current_user.id))
    db.commit()
    db.refresh(topic)
    serialized = _serialize_topic(topic)
    await hub.broadcast({"type": "community:topic-created", "topic": serialized})
    return serialized


@app.post(f"{settings.API_V1_STR}/community/topics/{{topic_id}}/upvote")
async def toggle_topic_upvote(
    topic_id: SafeId,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    topic = db.query(CommunityTopicModel).filter(CommunityTopicModel.id == topic_id).first()
    if not topic:
        raise HTTPException(status_code=404, detail="Tópico não encontrado.")
    existing = (
        db.query(TopicUpvoteModel)
        .filter(TopicUpvoteModel.topic_id == topic_id, TopicUpvoteModel.user_id == current_user.id)
        .first()
    )
    if existing:
        db.delete(existing)
    else:
        db.add(TopicUpvoteModel(topic_id=topic_id, user_id=current_user.id))
    db.commit()
    db.refresh(topic)
    serialized = _serialize_topic(topic)
    await hub.broadcast({"type": "community:topic-updated", "topic": serialized})
    return serialized


@app.post(f"{settings.API_V1_STR}/community/topics/{{topic_id}}/replies", status_code=201)
async def add_topic_reply(
    topic_id: SafeId,
    req: TopicReplyRequest,
    request: Request,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _check_write_rate_limit(request, "reply", current_user.id)
    topic = db.query(CommunityTopicModel).filter(CommunityTopicModel.id == topic_id).first()
    if not topic:
        raise HTTPException(status_code=404, detail="Tópico não encontrado.")
    reply = TopicReplyModel(topic_id=topic_id, author_id=current_user.id, content=req.content.strip())
    db.add(reply)
    db.commit()
    db.refresh(topic)
    serialized = _serialize_topic(topic)
    await hub.broadcast({"type": "community:topic-updated", "topic": serialized})
    return serialized


@app.patch(f"{settings.API_V1_STR}/community/topics/{{topic_id}}")
async def edit_topic(
    topic_id: SafeId,
    req: TopicCreateRequest,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    topic = db.query(CommunityTopicModel).filter(CommunityTopicModel.id == topic_id).first()
    if not topic:
        raise HTTPException(status_code=404, detail="Tópico não encontrado.")
    if topic.author_id != current_user.id and current_user.role not in ("founder", "admin"):
        raise HTTPException(status_code=403, detail="Você só pode editar seus próprios tópicos.")
    topic.title = req.title.strip()
    topic.content = req.content.strip()
    topic.tag = req.tag.strip() if req.tag and req.tag.strip() else None
    db.commit()
    db.refresh(topic)
    serialized = _serialize_topic(topic)
    await hub.broadcast({"type": "community:topic-updated", "topic": serialized})
    return serialized


@app.delete(f"{settings.API_V1_STR}/community/topics/{{topic_id}}/replies/{{reply_id}}")
async def delete_topic_reply(
    topic_id: SafeId,
    reply_id: SafeId,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    reply = (
        db.query(TopicReplyModel)
        .filter(TopicReplyModel.id == reply_id, TopicReplyModel.topic_id == topic_id)
        .first()
    )
    if not reply:
        raise HTTPException(status_code=404, detail="Resposta não encontrada.")
    if reply.author_id != current_user.id and current_user.role not in ("founder", "admin"):
        raise HTTPException(status_code=403, detail="Sem permissão para excluir esta resposta.")
    db.delete(reply)
    db.commit()
    topic = db.query(CommunityTopicModel).filter(CommunityTopicModel.id == topic_id).first()
    if topic:
        serialized = _serialize_topic(topic)
        await hub.broadcast({"type": "community:topic-updated", "topic": serialized})
    return {"deleted": True}


@app.delete(f"{settings.API_V1_STR}/community/topics/{{topic_id}}")
async def delete_topic(
    topic_id: SafeId,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    topic = db.query(CommunityTopicModel).filter(CommunityTopicModel.id == topic_id).first()
    if not topic:
        raise HTTPException(status_code=404, detail="Tópico não encontrado.")
    if topic.author_id != current_user.id and current_user.role not in ("founder", "admin"):
        raise HTTPException(status_code=403, detail="Sem permissão para excluir este tópico.")
    db.delete(topic)
    db.commit()
    await hub.broadcast({"type": "community:topic-deleted", "topicId": topic_id})
    return {"deleted": True}


def _is_ws_session_valid(user_id: str, token_version: int, token_exp: float | int) -> bool:
    if time.time() >= float(token_exp):
        return False
    db = SessionLocal()
    try:
        user = db.query(UserModel).filter(UserModel.id == user_id).first()
        return bool(user and (user.token_version or 0) == token_version)
    finally:
        db.close()


# --- WebSocket Realtime + WebRTC Signaling (Autenticação no primeiro frame JSON, sem token na URL) ---
@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    ws_origin = ws.headers.get("origin")
    if ws_origin:
        clean_origin = ws_origin.strip().lower().rstrip("/")
        allowed_origins = {o.strip().lower().rstrip("/") for o in settings.CORS_ORIGINS}
        host_header = (ws.headers.get("host") or "").strip().lower()
        if host_header:
            allowed_origins.add(f"https://{host_header}")
            allowed_origins.add(f"http://{host_header}")
        if clean_origin not in allowed_origins:
            await ws.close(code=4403, reason="Origin not allowed")
            return
    await ws.accept()
    try:
        raw_auth = await asyncio.wait_for(ws.receive_text(), timeout=5.0)
        if len(raw_auth.encode("utf-8")) > settings.WS_MAX_MESSAGE_BYTES:
            await ws.close(code=1009, reason="Payload too large")
            return
        auth_msg = json.loads(raw_auth)
    except Exception:
        await ws.close(code=4401)
        return

    token = auth_msg.get("token") if isinstance(auth_msg, dict) and auth_msg.get("type") == "auth" else None
    if not token:
        await ws.close(code=4401)
        return

    try:
        payload = decode_access_token(token, expected_type="access")
        user_id = payload["sub"]
        token_ver = int(payload.get("ver", 0))
        token_exp = float(payload["exp"])
    except (jwt.PyJWTError, KeyError, ValueError, TypeError):
        await ws.close(code=4401)
        return

    if not _is_ws_session_valid(user_id, token_ver, token_exp):
        await ws.close(code=4401)
        return

    # Registra socket autenticado no hub
    hub.user_sockets.setdefault(user_id, set()).add(ws)
    await ws.send_json({"type": "auth:ok", "userId": user_id})
    await hub.broadcast({"type": "presence:update", "userId": user_id, "status": "online"})

    last_revalidated = time.monotonic()
    try:
        while True:
            raw_text = await ws.receive_text()
            if len(raw_text.encode("utf-8")) > settings.WS_MAX_MESSAGE_BYTES:
                await ws.close(code=1009, reason="Message exceeds maximum size")
                break

            # Revalidação periódica de sessão (expiração e revogação entre réplicas)
            now_mono = time.monotonic()
            if now_mono - last_revalidated >= settings.WS_SESSION_REVALIDATE_SECONDS or time.time() >= token_exp:
                if not _is_ws_session_valid(user_id, token_ver, token_exp):
                    await ws.close(code=4401, reason="Session expired or revoked")
                    break
                last_revalidated = now_mono

            try:
                rate_limiter.check(
                    f"ws:{user_id}", settings.WS_RATE_LIMIT_MAX, settings.AUTH_RATE_LIMIT_WINDOW_SECONDS
                )
            except HTTPException:
                await ws.send_json({"type": "error", "detail": "Limite de mensagens WebSocket excedido."})
                continue

            try:
                data = json.loads(raw_text)
            except ValueError:
                continue
            if not isinstance(data, dict):
                continue

            msg_type = str(data.get("type", ""))
            if msg_type == "ping":
                await ws.send_json({"type": "pong"})
                continue

            channel_id = data.get("channelId")
            if msg_type.startswith("voice:") and isinstance(channel_id, str):
                db_check = SessionLocal()
                try:
                    allowed = _ensure_channel_access(db_check, channel_id, user_id)
                except HTTPException:
                    continue
                finally:
                    db_check.close()
                await hub.handle_voice_signal(user_id, data, allowed_users=allowed)

            elif msg_type == "typing" and isinstance(channel_id, str):
                db_check = SessionLocal()
                try:
                    allowed = _ensure_channel_access(db_check, channel_id, user_id)
                except HTTPException:
                    continue
                finally:
                    db_check.close()
                await hub.send_to_users(
                    allowed,
                    {
                        "type": "typing",
                        "channelId": channel_id,
                        "userId": user_id,
                        "displayName": str(data.get("displayName", ""))[:100],
                    },
                    exclude_user=user_id,
                )
            elif msg_type == "dm:typing" and isinstance(data.get("conversationId"), str):
                conv_id = str(data.get("conversationId", ""))[:64]
                db_check = SessionLocal()
                try:
                    parts = (
                        db_check.query(ConversationParticipantModel.user_id)
                        .filter(ConversationParticipantModel.conversation_id == conv_id)
                        .all()
                    )
                    part_ids = {p[0] for p in parts}
                    if user_id not in part_ids:
                        continue
                    other_ids = [uid for uid in part_ids if uid != user_id]
                    if other_ids:
                        blocked = (
                            db_check.query(UserBlockModel.id)
                            .filter(
                                (
                                    (UserBlockModel.blocker_id == user_id)
                                    & (UserBlockModel.blocked_id == other_ids[0])
                                )
                                | (
                                    (UserBlockModel.blocker_id == other_ids[0])
                                    & (UserBlockModel.blocked_id == user_id)
                                )
                            )
                            .first()
                        )
                        if blocked:
                            continue
                finally:
                    db_check.close()
                await hub.send_to_users(
                    part_ids,
                    {
                        "type": "dm:typing",
                        "conversationId": conv_id,
                        "userId": user_id,
                        "displayName": str(data.get("displayName", ""))[:100],
                        "isTyping": bool(data.get("isTyping", True)),
                    },
                    exclude_user=user_id,
                )
    except WebSocketDisconnect:
        pass
    finally:
        await hub.disconnect(user_id, ws)
        if user_id not in hub.user_sockets:
            db_pres = SessionLocal()
            try:
                pres = db_pres.query(UserPresenceModel).filter(UserPresenceModel.user_id == user_id).first()
                now_utc = datetime.now(UTC)
                if pres:
                    pres.status = "offline"
                    pres.last_seen_at = now_utc
                else:
                    db_pres.add(UserPresenceModel(user_id=user_id, status="offline", last_seen_at=now_utc))
                db_pres.commit()
            except Exception:
                pass
            finally:
                db_pres.close()


# Monta router modular de Mensagens Diretas (DM) completo
app.include_router(create_dm_router(get_current_user, get_client_ip, storage_backend))
