"""Configuration management for RAG API"""

import os
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable support"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # API Settings
    app_name: str = "RAG Vector Database API"
    app_version: str = "1.0.0"
    debug: bool = False

    # Server Settings
    host: str = "0.0.0.0"
    port: int = 8000

    # CORS Settings
    cors_origins: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    cors_allow_credentials: bool = True
    cors_allow_methods: List[str] = ["*"]
    cors_allow_headers: List[str] = ["*"]

    # LLM Settings
    google_api_key: str = ""
    openai_api_key: str = ""
    llm_provider: str = "gemini"
    llm_model: str = "gemini-2.0-flash"
    llm_temperature: float = 0.7

    # Vector Store Settings
    vector_store_type: str = "chroma"
    chroma_persist_directory: str = "./chroma_db"
    chroma_collection_name: str = "default"

    # RAG Settings
    default_chunk_size: int = 1000
    default_chunk_overlap: int = 200
    default_k: int = 4

    # Embedding Settings
    embedding_type: str = "huggingface"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    # Logging Settings
    log_level: str = "INFO"
    log_format: str = "json"  # "json" or "text"

    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins from environment or use default"""
        if isinstance(self.cors_origins, str):
            return [origin.strip() for origin in self.cors_origins.split(",")]
        return self.cors_origins


# Global settings instance
settings = Settings()
