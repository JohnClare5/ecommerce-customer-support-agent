"""Application settings."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Environment-driven application settings."""

    app_name: str = "E-commerce Customer Support Agent"
    app_env: str = "local"
    log_level: str = "INFO"
    database_url: str = "sqlite:///./data/dev/ecommerce_support.db"
    api_base_url: str = "http://localhost:8000"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


def get_settings() -> Settings:
    """Return application settings."""

    return Settings()
