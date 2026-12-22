"""
Configuration management for ToonNova API service.
Loads from environment variables using pydantic-settings.
"""

from typing import Literal
from pydantic import Field
from pydantic import model_validator as _validate

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration from environment variables."""

    # Application
    app_name: str = "ToonNova AI Studio"
    app_env: Literal["development", "staging", "production"] = "development"
    app_debug: bool = True
    timezone: str = "Asia/Kolkata"

    # Database
    database_url: str = "sqlite:///./data/toonnova.db"

    # Cache
    redis_url: str = "redis://localhost:6379/0"

    # API Providers
    llm_provider: Literal["openai", "anthropic", "gemini", "mock"] = "mock"
    llm_model_id: str = "gpt-4"
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    gemini_api_key: str = ""

    # Image Providers
    image_provider: Literal["openai", "gemini", "mock"] = "mock"
    image_model_id: str = "dall-e-3"

    # Video Providers
    video_provider: Literal["gemini", "runway", "mock"] = "mock"
    video_model_id: str = "gemini-2.0-flash"
    video_generation_timeout_seconds: int = 120
    video_max_duration_seconds: int = 60
    runwayml_api_secret: str = ""

    # TTS Providers
    tts_provider: Literal["elevenlabs", "openai", "google", "mock"] = "mock"
    tts_character_voice_ids: dict[str, str] = {}
    tts_narrator_voice_id: str = "default"
    elevenlabs_api_key: str = ""

    # YouTube
    youtube_channel_id: str = ""
    youtube_client_secrets_file: str = "./config/youtube_secrets.json"
    youtube_token_file: str = "./config/youtube_token.json"

    # Google Cloud
    google_cloud_project: str = ""
    google_application_credentials: str = ""

    # Storage
    storage_type: Literal["local", "s3"] = "local"
    storage_local_path: str = "./output"
    s3_bucket: str = ""
    s3_region: str = "us-east-1"
    s3_access_key_id: str = ""
    s3_secret_access_key: str = ""

    # Production Modes
    production_mode: Literal["economy", "hybrid", "premium"] = "economy"
    daily_long_video_target: int = 1
    daily_shorts_target: int = 2

    # Budget Controls
    max_daily_cost_usd: float = 0.0
    max_monthly_cost_usd: float = 0.0
    max_episode_cost_usd: float = 0.0

    # Rate Limits
    max_retries_per_scene: int = 2
    max_provider_concurrency: int = 2

    # Safety & Approval
    require_human_approval: bool = True
    private_upload_enabled: bool = False
    publishing_enabled: bool = False
    recurring_production_enabled: bool = False
    dry_run: bool = True

    # Scheduler
    scheduler_enabled: bool = False
    daily_production_start_time: str = Field(default="06:00", pattern=r"^([01][0-9]|2[0-3]):[0-5][0-9]$")
    long_video_publish_time: str = "22:30"
    short_1_publish_time: str = "18:30"
    short_2_publish_time: str = "03:30"

    # Notifications
    notifications_enabled: bool = False
    email_notifications_enabled: bool = False
    smtp_server: str = ""
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    notification_email_to: str = ""
    telegram_notifications_enabled: bool = False
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""

    # Logging
    log_level: str = "INFO"
    log_format: Literal["json", "text"] = "json"
    log_file: str = "./logs/toonnova.log"

    # Monitoring
    sentry_dsn: str = ""
    analytics_enabled: bool = False
    analytics_sample_rate: float = 0.1

    # Development
    mock_provider_delay_seconds: float = 0
    mock_provider_failure_rate: float = 0.0
    test_mode: bool = False
    fixtures_path: str = "./tests/fixtures"

    @_validate(mode="after")
    def enforce_mock_only(self):
        if (
            any(
                provider != "mock"
                for provider in (
                    self.llm_provider,
                    self.image_provider,
                    self.video_provider,
                    self.tts_provider,
                )
            )
            or self.storage_type != "local"
        ):
            raise ValueError("Only local mock providers are authorized")
        if any(
            limit != 0
            for limit in (
                self.max_episode_cost_usd,
                self.max_daily_cost_usd,
                self.max_monthly_cost_usd,
            )
        ):
            raise ValueError("Spending authorization is zero")
        if (
            self.publishing_enabled
            or self.private_upload_enabled
            or not (self.require_human_approval and self.dry_run)
        ):
            raise ValueError("Publishing and uploads are disabled")
        return self

    model_config = dict(env_file=".env.local", env_file_encoding="utf-8", case_sensitive=False)

    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.app_env == "production"

    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.app_env == "development"


def get_settings() -> Settings:
    """Get the global settings instance."""
    return Settings()
