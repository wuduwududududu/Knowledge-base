from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Knowledge Base Assistant"
    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    chat_model: str = "gpt-4o-mini"
    embedding_model: str = "text-embedding-3-small"
    data_dir: str = "data"
    top_k: int = 3
    chunk_size: int = 500
    chunk_overlap: int = 100
    min_similarity: float = 0.35

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def data_path(self) -> Path:
        return Path(self.data_dir)

    @property
    def upload_path(self) -> Path:
        return self.data_path / "uploads"

    @property
    def vector_path(self) -> Path:
        return self.data_path / "vector_store"

    @property
    def sqlite_path(self) -> Path:
        return self.data_path / "app.db"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
