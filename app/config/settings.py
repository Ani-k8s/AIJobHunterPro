"""Application Settings Module.

Manages application configurations using Pydantic Settings (v2 compatible with v1 fallback).
Handles environment variable parsing, type validation, defaults,
and directory existence verification.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal, Optional

from pydantic import Field, SecretStr

try:
    from pydantic_settings import BaseSettings, SettingsConfigDict
    from pydantic import field_validator
    HAS_PYDANTIC_V2 = True
except ImportError:
    from pydantic import BaseSettings, validator as field_validator  # type: ignore
    HAS_PYDANTIC_V2 = False

from app.config.constants import (
    APP_NAME,
    BASE_DIR,
    DATA_BROWSER_DIR,
    DATA_BROWSER_PROFILES_DIR,
    DATA_CACHE_DIR,
    DATA_COVER_LETTERS_DIR,
    DATA_DATABASE_DIR,
    DATA_DIR,
    DATA_DOWNLOADS_DIR,
    DATA_EXPORTS_DIR,
    DATA_GENERATED_DIR,
    DATA_JOBS_DIR,
    DATA_REPORTS_DIR,
    DATA_RESUMES_DIR,
    DATA_RESUME_VERSIONS_DIR,
    DATA_SCREENSHOTS_DIR,
    ENV_DEVELOPMENT,
    LOGS_DIR,
    PROMPTS_DIR,
)


class Settings(BaseSettings):
    """Production-ready application settings validated via Pydantic."""

    if HAS_PYDANTIC_V2:
        model_config = SettingsConfigDict(
            env_file=".env",
            env_file_encoding="utf-8",
            case_sensitive=False,
            extra="ignore",
        )
    else:
        class Config:
            env_file = ".env"
            env_file_encoding = "utf-8"
            case_sensitive = False
            extra = "ignore"

    # --------------------------------------------------------------------------
    # General Application Settings
    # --------------------------------------------------------------------------
    app_name: str = Field(default=APP_NAME, description="Name of the application")
    app_env: Literal["development", "staging", "production", "testing"] = Field(
        default=ENV_DEVELOPMENT, description="Execution environment"
    )
    debug: bool = Field(default=True, description="Enable debug mode")
    log_level: str = Field(default="INFO", description="Logging verbosity level")

    # --------------------------------------------------------------------------
    # Database Settings
    # --------------------------------------------------------------------------
    database_url: str = Field(
        default=f"sqlite+aiosqlite:///{DATA_DATABASE_DIR / 'ai_job_hunter.db'}",
        description="Async database connection string",
    )
    database_echo: bool = Field(
        default=False, description="Enable SQL query log echoing"
    )

    # --------------------------------------------------------------------------
    # AI Provider Settings (Prepared for Future Business Logic)
    # --------------------------------------------------------------------------
    openai_api_key: Optional[SecretStr] = Field(
        default=None, description="OpenAI API key"
    )
    anthropic_api_key: Optional[SecretStr] = Field(
        default=None, description="Anthropic API key"
    )
    default_llm_model: str = Field(
        default="qwen2.5:3b", description="Default AI model name"
    )

    # --------------------------------------------------------------------------
    # Ollama Local AI Settings
    # --------------------------------------------------------------------------
    ollama_host: str = Field(
        default="http://localhost:11434", description="Ollama local server URL"
    )
    ollama_model: str = Field(
        default="qwen2.5:3b", description="Default Ollama model"
    )
    ollama_timeout_seconds: int = Field(
        default=60, description="Ollama request timeout in seconds"
    )

    # --------------------------------------------------------------------------
    # Browser Automation Settings (Prepared for Future Business Logic)
    # --------------------------------------------------------------------------
    browser_headless: bool = Field(
        default=True, description="Run browser automation in headless mode"
    )
    browser_timeout: int = Field(
        default=30000, description="Browser action timeout in milliseconds"
    )

    # --------------------------------------------------------------------------
    # Scheduler Settings (Prepared for Future Business Logic)
    # --------------------------------------------------------------------------
    scheduler_enabled: bool = Field(
        default=False, description="Enable background automated scheduler"
    )
    scheduler_interval_minutes: int = Field(
        default=60, description="Job hunt interval in minutes"
    )

    # --------------------------------------------------------------------------
    # Path References
    # --------------------------------------------------------------------------
    base_dir: Path = BASE_DIR
    data_dir: Path = DATA_DIR
    logs_dir: Path = LOGS_DIR
    prompts_dir: Path = PROMPTS_DIR

    @classmethod
    def validate_log_level_func(cls, value: str) -> str:
        """Ensure log level is uppercase and valid."""
        allowed_levels = {"TRACE", "DEBUG", "INFO", "SUCCESS", "WARNING", "ERROR", "CRITICAL"}
        upper_val = str(value).upper()
        if upper_val not in allowed_levels:
            raise ValueError(f"Invalid log level: {value}. Must be one of {allowed_levels}")
        return upper_val

    def ensure_directories_exist(self) -> None:
        """Create critical application directories if they do not already exist."""
        required_dirs = [
            self.data_dir,
            self.logs_dir,
            self.prompts_dir,
            DATA_JOBS_DIR,
            DATA_RESUMES_DIR,
            DATA_GENERATED_DIR,
            DATA_COVER_LETTERS_DIR,
            DATA_BROWSER_DIR,
            DATA_DOWNLOADS_DIR,
            DATA_SCREENSHOTS_DIR,
            DATA_CACHE_DIR,
            DATA_DATABASE_DIR,
            DATA_EXPORTS_DIR,
            DATA_REPORTS_DIR,
            DATA_RESUME_VERSIONS_DIR,
            DATA_BROWSER_PROFILES_DIR,
        ]
        for directory in required_dirs:
            directory.mkdir(parents=True, exist_ok=True)


if HAS_PYDANTIC_V2:
    Settings.validate_log_level = field_validator("log_level", mode="before")(Settings.validate_log_level_func)  # type: ignore
else:
    Settings.validate_log_level = field_validator("log_level", pre=True)(Settings.validate_log_level_func)  # type: ignore


@lru_cache
def get_settings() -> Settings:
    """Return a cached singleton instance of application Settings."""
    settings = Settings()
    settings.ensure_directories_exist()
    return settings
