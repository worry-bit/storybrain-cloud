from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for the API service."""

    model_config = SettingsConfigDict(env_prefix="STORYBRAIN_", env_file=".env", extra="ignore")

    env: str = "local"
    storage_backend: str = "memory"
    mock_story_count: int = 1000
    enable_mock_tts: bool = True
    database_url: str | None = Field(default=None, validation_alias="DATABASE_URL")


settings = Settings()
