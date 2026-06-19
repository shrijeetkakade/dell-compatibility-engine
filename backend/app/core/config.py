# ═══════════════════════════════════════════════════════════
# Dell Compatibility Engine — Application Configuration
# ═══════════════════════════════════════════════════════════

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ─── Application ──────────────────────────────────────
    app_name: str = "Dell Compatibility Engine"
    app_version: str = "1.0.0"
    environment: Literal["development", "staging", "production"] = "development"
    secret_key: str = "super-secret-key-change-me"
    debug: bool = True
    log_level: str = "INFO"
    api_prefix: str = "/api/v1"

    # ─── CORS ─────────────────────────────────────────────
    cors_origins: list[str] = [
        "http://localhost:3000",
        "http://localhost:80",
        "http://127.0.0.1:3000",
    ]

    # ─── Auth ─────────────────────────────────────────────
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 7
    algorithm: str = "HS256"

    # ─── PostgreSQL ───────────────────────────────────────
    database_url: str = "postgresql+asyncpg://dell_admin:dell_secure_2024@localhost:5432/dell_compat"
    db_pool_size: int = 20
    db_max_overflow: int = 10
    db_echo: bool = False

    # ─── Neo4j ────────────────────────────────────────────
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "dell_graph_2024"

    # ─── Qdrant ───────────────────────────────────────────
    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    qdrant_collection: str = "dell_compatibility"
    qdrant_vector_size: int = 3072

    # ─── Redis ────────────────────────────────────────────
    redis_url: str = "redis://:dell_cache_2024@localhost:6379/0"
    redis_ttl: int = 3600

    # ─── OpenAI ───────────────────────────────────────────
    openai_api_key: str = ""
    openai_model: str = "gpt-4.1"
    openai_embedding_model: str = "text-embedding-3-large"
    openai_max_tokens: int = 4096
    openai_temperature: float = 0.1

    # ─── Upload ───────────────────────────────────────────
    upload_dir: str = "/app/uploads"
    max_upload_size_mb: int = 500
    allowed_extensions: list[str] = [".pdf", ".docx", ".xlsx", ".csv", ".txt"]

    @property
    def async_database_url(self) -> str:
        return self.database_url

    @property
    def sync_database_url(self) -> str:
        return self.database_url.replace("+asyncpg", "")


@lru_cache
def get_settings() -> Settings:
    """Cached settings singleton."""
    return Settings()
