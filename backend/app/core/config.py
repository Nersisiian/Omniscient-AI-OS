from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    environment: str = "local"
    log_level: str = "INFO"
    project_name: str = "omniscient-ai-os"

    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_public_base_url: str = "http://localhost:8000"
    frontend_public_base_url: str = "http://localhost:5173"

    openai_api_key: str | None = None
    openai_model: str = "gpt-4.1-mini"

    database_url: str = "postgresql+psycopg://omniscient:omniscient@postgres:5432/omniscient"

    redis_url: str = "redis://redis:6379/0"
    celery_broker_url: str = "redis://redis:6379/1"
    celery_result_backend: str = "redis://redis:6379/2"

    chroma_host: str = "chroma"
    chroma_port: int = 8000
    chroma_collection: str = "omniscient_memory"
    chroma_persist_path: str = "./.chroma"

    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embeddings_backend: str = "sentence_transformers"  # sentence_transformers|hash

    playwright_headless: bool = True
    enable_desktop_automation: bool = False

    # Simulation / local dev toggles
    llm_mock: bool = False  # if true, run deterministic agents without OpenAI
    events_backend: str = "redis"  # redis|inmemory
    task_execution_mode: str = "celery"  # celery|inline


settings = Settings()

