"""
Application configuration.
Reads environment variables from a .env file using Pydantic Settings.
"""

from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    """Central configuration loaded from environment / .env file."""

    # ── Database ─────────────────────────────────────────
    DATABASE_URL: str = "postgresql://classipaws:classipaws@localhost:5432/classipaws"

    # ── JWT ──────────────────────────────────────────────
    JWT_SECRET_KEY: str = "your-super-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 1440  # 24 hours

    # ── S3 / MinIO ───────────────────────────────────────
    S3_ENDPOINT_URL: str = "http://localhost:9000"
    S3_ACCESS_KEY: str = "minioadmin"
    S3_SECRET_KEY: str = "minioadmin"
    S3_BUCKET_NAME: str = "classipaws-images"

    # ── ML Model ─────────────────────────────────────────
    MODEL_PATH: str = "../model/modelv1.keras"

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
    }


# Singleton instance used across the application
settings = Settings()
