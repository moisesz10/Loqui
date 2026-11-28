import os
import secrets

from pydantic_settings import BaseSettings, SettingsConfigDict

_IS_PROD = os.getenv("ENV", "dev") == "prod"
_EPHEMERAL_DEV_SECRET = secrets.token_urlsafe(48)


class Settings(BaseSettings):
    PROJECT_NAME: str = "Loqui API"
    API_V1_STR: str = "/api/v1"
    ENV: str = os.getenv("ENV", "dev")

    # Em dev/test gera segredo efêmero aleatório por processo; em prod exige SECRET_KEY via ambiente
    SECRET_KEY: str = os.getenv("SECRET_KEY") or ("" if _IS_PROD else _EPHEMERAL_DEV_SECRET)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60  # 1 hora (curta duração + refresh)
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    COOKIE_SECURE: bool = _IS_PROD
    COOKIE_SAMESITE: str = "lax"
    PASSWORD_RESET_EXPIRE_MINUTES: int = 15
    MAX_FAILED_LOGIN_ATTEMPTS: int = 5
    ACCOUNT_LOCKOUT_MINUTES: int = 15
    RATE_LIMIT_ENABLED: bool = os.getenv("ENV", "dev") != "test"

    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./loqui.db")
    # Em produção, rode migrações com um usuário migrador separado e mantenha o usuário da app sem DDL
    DB_AUTO_CREATE: bool = not _IS_PROD
    ALLOWED_HOSTS: list[str] = (
        ["api.loqui.app", "loqui.app", "www.loqui.app"] if _IS_PROD else ["*"]
    )
    CORS_ORIGINS: list[str] = (
        [
            "https://loqui.app",
            "https://www.loqui.app",
            "tauri://localhost",
            "https://tauri.localhost",
        ]
        if _IS_PROD
        else [
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:1420",
            "tauri://localhost",
            "https://tauri.localhost",
        ]
    )
    TRUSTED_PROXIES: list[str] = [
        "127.0.0.1",
        "::1",
        "10.0.0.0/8",
        "172.16.0.0/12",
        "192.168.0.0/16",
        "100.64.0.0/10",
    ]
    MAX_UPLOAD_BYTES: int = 10 * 1024 * 1024  # 10 MB
    AUTH_RATE_LIMIT_MAX: int = 10
    AUTH_RATE_LIMIT_WINDOW_SECONDS: int = 60
    UPLOAD_RATE_LIMIT_MAX: int = 30
    INVITE_RATE_LIMIT_MAX: int = 20
    API_WRITE_RATE_LIMIT_MAX: int = 60

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def is_prod(self) -> bool:
        return self.ENV == "prod"


settings = Settings()

if settings.is_prod and (
    not settings.SECRET_KEY
    or len(settings.SECRET_KEY) < 32
    or "troque" in settings.SECRET_KEY.lower()
    or "change-in-production" in settings.SECRET_KEY.lower()
):
    raise RuntimeError("Em produção, defina uma SECRET_KEY segura (>= 32 caracteres) via variável de ambiente.")
