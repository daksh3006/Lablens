from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Lablens"
    environment: Literal["development", "staging", "production"] = "development"
    frontend_origin: str = "http://localhost:3000"
    auto_purge_hours: int = 24
    privacy_contact_email: str = "privacy@lablens.example"
    max_upload_mb: int = 15

    # Database
    database_url: str = "sqlite+aiosqlite:///./lablens_dev.db"

    # Storage
    storage_backend: Literal["local", "s3"] = "local"
    s3_endpoint_url: str | None = None
    s3_bucket: str = "lablens-ephemeral"
    s3_region: str = "ap-south-1"
    s3_access_key_id: str | None = None
    s3_secret_access_key: str | None = None
    local_upload_dir: str = "./.ephemeral_uploads"

    # OCR
    ocr_provider: Literal["auto", "textract", "documentai", "groq_vision", "tesseract"] = "auto"
    groq_vision_model: str = "meta-llama/llama-4-scout-17b-16e-instruct"
    aws_region: str = "ap-south-1"
    aws_access_key_id: str | None = None
    aws_secret_access_key: str | None = None
    google_cloud_project: str | None = None
    document_ai_location: str = "us"
    document_ai_processor_id: str | None = None

    # Groq LLM
    groq_api_key: str | None = None
    groq_model: str = "llama-3.3-70b-versatile"
    groq_guard_model: str = "llama-3.1-8b-instant"
    groq_timeout_seconds: float = 20.0


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
