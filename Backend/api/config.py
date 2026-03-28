"""Application settings via Pydantic v2 BaseSettings."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import AnyHttpUrl, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Application ────────────────────────────────────────────────────────
    app_env: Literal["development", "staging", "production"] = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    secret_key: str = Field(..., min_length=32)
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 7

    # ── Database ────────────────────────────────────────────────────────────
    database_url: str = Field(..., alias="DATABASE_URL")
    sync_database_url: str = Field(..., alias="SYNC_DATABASE_URL")

    # ── Redis / Celery ──────────────────────────────────────────────────────
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/1"

    # ── Qdrant ──────────────────────────────────────────────────────────────
    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    qdrant_collection_docs: str = "devmind_docs"
    qdrant_collection_code: str = "devmind_code"

    # ── OpenAI ──────────────────────────────────────────────────────────────
    openai_api_key: str = Field(..., alias="OPENAI_API_KEY")
    openai_embedding_model: str = "text-embedding-3-small"
    openai_chat_model: str = "gpt-4o"

    # ── Groq ────────────────────────────────────────────────────────────────
    groq_api_key: str = ""
    groq_model: str = "llama3-70b-8192"

    # ── GitHub ──────────────────────────────────────────────────────────────
    github_token: str = Field(default="", alias="GITHUB_TOKEN")
    github_webhook_secret: str = Field(default="", alias="GITHUB_WEBHOOK_SECRET")

    # ── MLflow ──────────────────────────────────────────────────────────────
    mlflow_tracking_uri: str = "http://localhost:5000"

    # ── Rate Limiting ────────────────────────────────────────────────────────
    rate_limit_per_minute: int = 60

    # ── Frontend ─────────────────────────────────────────────────────────────
    frontend_url: str = "http://localhost:3000"

    # ── Multimodal ───────────────────────────────────────────────────────────
    whisper_model: str = "base"
    clip_model: str = "ViT-B/32"

    # ── File Storage ─────────────────────────────────────────────────────────
    upload_dir: Path = Path("/tmp/devmind_uploads")
    max_upload_size_mb: int = 50

    @field_validator("upload_dir", mode="after")
    @classmethod
    def create_upload_dir(cls, v: Path) -> Path:
        v.mkdir(parents=True, exist_ok=True)
        return v

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
