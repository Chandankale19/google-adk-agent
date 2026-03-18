"""
Central configuration for LLM models and system settings.
"""

import os


class ModelConfig:
    """
    Configuration class for LLM models used across agents.
    """

    # Primary model
    DEFAULT_MODEL = os.getenv(
        "GEMINI_MODEL"
    )

    # Fallback model if quota exceeded
    FALLBACK_MODEL = "gemini-2.0-flash"

    # Retry configuration
    MAX_RETRIES = 3
    RETRY_DELAY_SECONDS = 20


from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    google_api_key: str
    tavily_api_key: str | None = None
    adk_environment: str = "development"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()