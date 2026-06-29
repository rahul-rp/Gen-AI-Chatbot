from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application Settings
    """

    # -------------------------------------------------
    # Application
    # -------------------------------------------------
    APP_NAME: str = "Gen AI Chatbot"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # -------------------------------------------------
    # Server
    # -------------------------------------------------
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # -------------------------------------------------
    # OpenAI
    # -------------------------------------------------
    OPENAI_API_KEY: str
    CHAT_MODEL: str = "gpt-4.1"
    EMBEDDING_MODEL: str = "text-embedding-3-small"

    # -------------------------------------------------
    # LlamaIndex
    # -------------------------------------------------
    CHUNK_SIZE: int = 1024
    CHUNK_OVERLAP: int = 200
    TOP_K: int = 5

    # -------------------------------------------------
    # ChromaDB
    # -------------------------------------------------
    CHROMA_DB_PATH: str = "./vector_store"
    CHROMA_COLLECTION: str = "documents"

    # -------------------------------------------------
    # File Upload
    # -------------------------------------------------
    PDF_UPLOAD_PATH: str = "./documents/uploaded"

    # -------------------------------------------------
    # Logging
    # -------------------------------------------------
    LOG_LEVEL: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()