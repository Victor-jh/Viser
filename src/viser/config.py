"""Application configuration with layered loading (env → TOML → defaults)."""

from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings


class DatabaseSettings(BaseSettings):
    url: str = "sqlite+aiosqlite:///./viser.db"
    echo: bool = False


class RedisSettings(BaseSettings):
    url: str = "redis://localhost:6379/0"
    enabled: bool = False


class AuthSettings(BaseSettings):
    secret_key: str = "change-me-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30


class Settings(BaseSettings):
    model_config = {"env_prefix": "VISER_", "env_nested_delimiter": "__"}

    app_name: str = "Viser"
    debug: bool = False
    host: str = "0.0.0.0"
    port: int = 8000
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    redis: RedisSettings = Field(default_factory=RedisSettings)
    auth: AuthSettings = Field(default_factory=AuthSettings)

    config_path: Path = Path("config/settings.toml")


settings = Settings()
