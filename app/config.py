from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")
    app_name: str = "Auth API"
    environment: str = "development"
    database_url: str = "sqlite:///./auth.db"
    jwt_secret: str = ""
    jwt_issuer: str = "auth-api"
    access_token_minutes: int = 30
    rate_limit: str = "30/minute"
    rate_limit_storage_uri: str = "memory://"
    cors_origins: str = ""

    @field_validator("jwt_secret")
    @classmethod
    def require_secret_in_production(cls, value: str, info) -> str:
        if info.data.get("environment", "development") == "production" and len(value) < 32:
            raise ValueError("JWT_SECRET must contain at least 32 characters in production")
        return value or "local-development-secret-change-me"

@lru_cache
def get_settings() -> Settings:
    return Settings()
