import os
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict

_DEV_DEFAULT_SECRET = "loqui-dev-secret-key-change-in-production-32bytes-minimum"


class Settings(BaseSettings):
    PROJECT_NAME: str = "Loqui API"
    API_V1_STR: str = "/api/v1"
    ENV: str = os.getenv("ENV", "dev")

    SECRET_KEY: str = os.getenv("SECRET_KEY", _DEV_DEFAULT_SECRET)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 dias

    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./loqui.db")
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:1420",
        "tauri://localhost",
        "https://tauri.localhost",
    ]
    MAX_UPLOAD_BYTES: int = 10 * 1024 * 1024  # 10 MB
    AUTH_RATE_LIMIT_MAX: int = 10
    AUTH_RATE_LIMIT_WINDOW_SECONDS: int = 60

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def is_prod(self) -> bool:
        return self.ENV == "prod"


settings = Settings()

if settings.is_prod and (settings.SECRET_KEY == _DEV_DEFAULT_SECRET or len(settings.SECRET_KEY) < 32):
    raise RuntimeError("Em produção, defina uma SECRET_KEY segura (>= 32 caracteres) via variável de ambiente.")
