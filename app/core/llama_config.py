from llama_index.core import Settings

from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.llms.openai import OpenAI

from app.core.config import settings


def initialize_llama_index() -> None:
    """
    Configure global LlamaIndex settings.
    This should be called once during application startup.
    """
    # `Settings` here is LlamaIndex's global config singleton (llama_index.core.Settings),
    # distinct from the app-level `settings` object (app.core.config.Settings).
    # Any model or chunking config set here applies across all indexing and retrieval operations.

    Settings.llm = OpenAI(
        model=settings.CHAT_MODEL,
        api_key=settings.OPENAI_API_KEY,
    )

    Settings.embed_model = OpenAIEmbedding(
        model=settings.EMBEDDING_MODEL,
        api_key=settings.OPENAI_API_KEY,
    )

    # chunk_size controls how many tokens each text chunk contains.
    # chunk_overlap ensures adjacent chunks share some tokens to preserve context at boundaries.
    Settings.chunk_size = settings.CHUNK_SIZE
    Settings.chunk_overlap = settings.CHUNK_OVERLAP