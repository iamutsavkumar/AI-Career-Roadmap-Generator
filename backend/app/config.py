"""
Centralized application configuration.
Loads values from environment variables / .env file using pydantic-settings.
"""

from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "AI Career Roadmap Generator"
    APP_ENV: str = "development"
    DEBUG: bool = True

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # CORS
    ALLOWED_ORIGINS: str = (
    "http://localhost:3000,"
    "http://localhost:5173,"
    "http://127.0.0.1:5173,"
    "http://192.168.29.132:5173"
    )

    # Database
    DATABASE_URL: str = "sqlite:///./career_roadmap.db"

    # File Upload
    UPLOAD_DIR: str = "uploads"
    MAX_FILE_SIZE_MB: int = 10
    ALLOWED_EXTENSIONS: str = ".pdf"

    # NLP
    SPACY_MODEL: str = "en_core_web_sm"
    SENTENCE_TRANSFORMER_MODEL: str = "all-MiniLM-L6-v2"

    # Authentication / JWT (Phase 15)
    JWT_SECRET_KEY: str = "CHANGE_ME_IN_PRODUCTION_use_a_long_random_string"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours

    # AI Career Coach / LLM provider (Phase 14) — provider-agnostic.
    # Set LLM_PROVIDER to "openai" or "gemini"; the app picks the matching
    # client at runtime. If no API key is configured for the selected
    # provider, the chatbot endpoint returns a clear configuration error
    # instead of crashing or silently no-op'ing.
    LLM_PROVIDER: str = "openai"  # "openai" | "gemini"
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-1.5-flash"
    CHAT_HISTORY_MAX_MESSAGES: int = 20  # messages of memory to replay per request

    # Admin bootstrap (Phase 20) — optional convenience for first deploy
    ADMIN_BOOTSTRAP_EMAIL: str = ""
    ADMIN_BOOTSTRAP_PASSWORD: str = ""

    # Logging
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    @property
    def allowed_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",") if origin.strip()]

    @property
    def allowed_extensions_list(self) -> List[str]:
        return [ext.strip().lower() for ext in self.ALLOWED_EXTENSIONS.split(",") if ext.strip()]

    @property
    def max_file_size_bytes(self) -> int:
        return self.MAX_FILE_SIZE_MB * 1024 * 1024


settings = Settings()

print("=" * 60)
print("Allowed Origins:", settings.allowed_origins_list)
print("=" * 60)

# Ensure upload directory exists at import time
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
