from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import get_settings


settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Manage application startup and shutdown operations."""

    print(
        f"Starting {settings.app_name} "
        f"version {settings.app_version} "
        f"in {settings.app_environment}"
    )

    yield

    print(f"Stopping {settings.app_name}")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Internal API for secure document ingestion, semantic search "
        "and retrieval-augmented generation."
    ),
    debug=settings.debug,
    lifespan=lifespan,
)

app.include_router(
    api_router,
    prefix=settings.api_prefix,
)


@app.get("/", tags=["Root"])
def root() -> dict[str, str]:
    """Return basic service information."""

    return {
        "service": settings.app_name,
        "version": settings.app_version,
        "documentation": "/docs",
        "health": f"{settings.api_prefix}/health",
    }