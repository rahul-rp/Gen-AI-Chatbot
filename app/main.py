from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.api.home import router as home_router
from app.api.routes import api_router
from app.core.config import settings
from app.core.llama_config import initialize_llama_index


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application startup/shutdown events.
    """
    # Must run before any request is handled — LlamaIndex uses a global Settings
    # singleton that must be configured with the LLM and embedding model upfront.
    initialize_llama_index()
    yield

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan,
)

app.include_router(home_router)
app.include_router(api_router)