from functools import lru_cache

from pydantic import PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings."""

    database_url: PostgresDsn
    database_echo: bool = False
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_reload: bool = False
    environment: str = "development"
    secret_key: str = "change-this-in-production"

    # Identity is verified against an externally issued HS256 JWT.
    # No default secret is provided: protected operations fail closed.
    auth_jwt_secret: str | None = None
    auth_jwt_issuer: str = "ourself-identity"
    auth_jwt_audience: str = "ourself-trading-api"

    # Comma-separated exact origins. Empty means no browser origins are allowed.
    cors_allowed_origins: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    @property
    def cors_origins(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.cors_allowed_origins.split(",")
            if origin.strip()
        ]


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
