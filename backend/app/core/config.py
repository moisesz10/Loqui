import json
import os
import secrets
from typing import Annotated, Any, Literal

from pydantic import AliasChoices, Field, field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

_EPHEMERAL_DEV_SECRET = secrets.token_urlsafe(48)

_PROD_DEFAULT_CORS = [
    "https://loquichat.com.br",
    "https://www.loquichat.com.br",
    "https://loqui.app",
    "https://www.loqui.app",
    "tauri://localhost",
    "http://tauri.localhost",
    "https://tauri.localhost",
]
_DEV_DEFAULT_CORS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:1420",
    "tauri://localhost",
    "http://tauri.localhost",
    "https://tauri.localhost",
]
_PROD_DEFAULT_HOSTS = [
    "api.loquichat.com.br",
    "loquichat.com.br",
    "www.loquichat.com.br",
    "api.loqui.app",
    "loqui.app",
    "www.loqui.app",
]


class Settings(BaseSettings):
    PROJECT_NAME: str = "Loqui API"
    API_V1_STR: str = "/api/v1"
    ENV: Literal["dev", "test", "prod"] = "dev"
    DEBUG: bool | None = None

    # Segredo JWT: efêmero em dev/test; obrigatório e forte (>= 32 chars) em prod
    SECRET_KEY: str = ""
    ALGORITHM: str = "HS256"
    JWT_ISSUER: str = "loqui-api"
    JWT_AUDIENCE: str = "loqui-client"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    COOKIE_SECURE: bool | None = None
    COOKIE_SAMESITE: Literal["lax", "strict", "none"] = "lax"
    PASSWORD_RESET_EXPIRE_MINUTES: int = 15
    MAX_FAILED_LOGIN_ATTEMPTS: int = 5
    ACCOUNT_LOCKOUT_MINUTES: int = 15

    # Banco de dados e Redis
    DATABASE_URL: str = "sqlite:///./loqui.db"
    DB_AUTO_CREATE: bool | None = None
    REDIS_URL: str | None = None
    RATE_LIMIT_ENABLED: bool | None = None
    RATE_LIMIT_FAIL_CLOSED: bool = False

    # Rede e segurança HTTP
    ALLOWED_HOSTS: Annotated[list[str] | None, NoDecode] = None
    CORS_ORIGINS: Annotated[list[str] | None, NoDecode] = None
    TRUSTED_PROXIES: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: [
            "127.0.0.1",
            "::1",
            "10.0.0.0/8",
            "172.16.0.0/12",
            "192.168.0.0/16",
            "100.64.0.0/10",
        ]
    )

    # Limites de API e WebSocket
    MAX_UPLOAD_BYTES: int = 10 * 1024 * 1024  # 10 MB
    MAX_DM_ATTACHMENT_BYTES: int = 25 * 1024 * 1024  # 25 MB para anexos/vídeos de DM
    AUTH_RATE_LIMIT_MAX: int = 10
    AUTH_RATE_LIMIT_WINDOW_SECONDS: int = 60
    UPLOAD_RATE_LIMIT_MAX: int = 30
    INVITE_RATE_LIMIT_MAX: int = 20
    API_WRITE_RATE_LIMIT_MAX: int = 60
    WS_MAX_MESSAGE_BYTES: int = 16 * 1024  # 16 KB
    WS_RATE_LIMIT_MAX: int = 60
    WS_SESSION_REVALIDATE_SECONDS: int = 60

    # WebRTC STUN/TURN (credenciais efêmeras geradas no servidor via HMAC-SHA1)
    STUN_URLS: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: [
            "stun:stun.l.google.com:19302",
            "stun:stun1.l.google.com:19302",
        ]
    )
    TURN_URLS: Annotated[list[str], NoDecode] = Field(default_factory=list)
    TURN_SECRET: str = ""
    TURN_TTL_SECONDS: int = Field(
        default=3600,
        validation_alias=AliasChoices("TURN_TTL", "TURN_TTL_SECONDS"),
    )
    # Provedor TURN gerenciado opcional (ex: Metered.ca — buscado no servidor sem expor API key ao cliente)
    METERED_TURN_DOMAIN: str = ""
    METERED_API_KEY: str = ""

    # E-mail Transacional (Resend | SMTP | Log)
    FRONTEND_URL: str = "http://localhost:5173"
    EMAIL_PROVIDER: Literal["resend", "smtp", "log"] = "log"
    RESEND_API_KEY: str = ""
    EMAIL_FROM: str = "Loqui <no-reply@loqui.app>"
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""

    # Storage Externo (local em dev/test | s3 para Cloudflare R2 / AWS S3 em produção)
    STORAGE_PROVIDER: Literal["local", "s3"] = "local"
    S3_ENDPOINT_URL: str = ""
    S3_BUCKET: str = ""
    S3_ACCESS_KEY_ID: str = ""
    S3_SECRET_ACCESS_KEY: str = ""
    S3_REGION: str = "auto"

    # Observabilidade (Sentry opcional)
    SENTRY_DSN: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @field_validator("ALLOWED_HOSTS", "CORS_ORIGINS", "TRUSTED_PROXIES", "STUN_URLS", "TURN_URLS", mode="before")
    @classmethod
    def parse_str_list(cls, value: Any) -> Any:
        if value is None or isinstance(value, list):
            return value
        if isinstance(value, str):
            raw = value.strip()
            if not raw:
                return []
            if raw.startswith("["):
                parsed = json.loads(raw)
                if isinstance(parsed, list):
                    return [str(item).strip() for item in parsed if str(item).strip()]
            return [item.strip() for item in raw.split(",") if item.strip()]
        return value

    @model_validator(mode="after")
    def finalize_and_validate_environment(self) -> "Settings":
        # Normaliza URLs padrão do Railway/Heroku (postgres:// ou postgresql://) para driver psycopg3
        if self.DATABASE_URL.startswith("postgres://"):
            self.DATABASE_URL = self.DATABASE_URL.replace("postgres://", "postgresql+psycopg://", 1)
        elif self.DATABASE_URL.startswith("postgresql://") and "+psycopg" not in self.DATABASE_URL:
            self.DATABASE_URL = self.DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1)

        is_prod = self.ENV == "prod"

        if self.DEBUG is None:
            self.DEBUG = not is_prod
        if self.COOKIE_SECURE is None:
            self.COOKIE_SECURE = is_prod
        if self.DB_AUTO_CREATE is None:
            self.DB_AUTO_CREATE = not is_prod
        if self.RATE_LIMIT_ENABLED is None:
            self.RATE_LIMIT_ENABLED = self.ENV != "test"
        if self.ALLOWED_HOSTS is None:
            self.ALLOWED_HOSTS = list(_PROD_DEFAULT_HOSTS) if is_prod else ["*"]
        if self.CORS_ORIGINS is None:
            self.CORS_ORIGINS = list(_PROD_DEFAULT_CORS) if is_prod else list(_DEV_DEFAULT_CORS)

        # Garante que as origens do App Desktop oficial (Tauri 2 — Linux/macOS/Windows)
        # permaneçam permitidas mesmo quando CORS_ORIGINS for customizada no ambiente.
        for desktop_origin in ("tauri://localhost", "http://tauri.localhost", "https://tauri.localhost"):
            if desktop_origin not in self.CORS_ORIGINS:
                self.CORS_ORIGINS.append(desktop_origin)

        # Em Railway, permite o host interno de healthcheck sem abrir wildcard
        if is_prod and os.getenv("RAILWAY_ENVIRONMENT") and "healthcheck.railway.app" not in self.ALLOWED_HOSTS:
            self.ALLOWED_HOSTS.append("healthcheck.railway.app")

        if not self.SECRET_KEY and not is_prod:
            self.SECRET_KEY = _EPHEMERAL_DEV_SECRET

        if is_prod:
            if (
                not self.SECRET_KEY
                or len(self.SECRET_KEY) < 32
                or "troque" in self.SECRET_KEY.lower()
                or "change-in-production" in self.SECRET_KEY.lower()
            ):
                raise RuntimeError(
                    "Em produção, defina uma SECRET_KEY segura (>= 32 caracteres) via variável de ambiente."
                )
            if self.DEBUG:
                raise RuntimeError("Em produção, DEBUG não pode estar habilitado.")
            if "*" in self.ALLOWED_HOSTS:
                raise RuntimeError("Em produção, ALLOWED_HOSTS não pode conter wildcard '*'.")
            if any(o.startswith(("http://localhost", "http://127.0.0.1")) or o == "*" for o in self.CORS_ORIGINS):
                raise RuntimeError("Em produção, CORS_ORIGINS não pode conter localhost ou wildcard '*'.")
            if self.COOKIE_SAMESITE == "none" and not self.COOKIE_SECURE:
                raise RuntimeError("Cookies com SameSite=none exigem COOKIE_SECURE=true.")

        return self

    @property
    def is_prod(self) -> bool:
        return self.ENV == "prod"


settings = Settings()
