from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

from app.core.config import get_settings


router = APIRouter(prefix="/health", tags=["Health"])


class HealthResponse(BaseModel):
    status: Literal["healthy"]
    service: str
    version: str
    environment: str


class ReadinessResponse(BaseModel):
    status: Literal["ready"]


@router.get(
    "",
    response_model=HealthResponse,
    summary="Check application health",
)
def health_check() -> HealthResponse:
    """Confirm that the API process is running."""

    settings = get_settings()

    return HealthResponse(
        status="healthy",
        service=settings.app_name,
        version=settings.app_version,
        environment=settings.app_environment,
    )


@router.get(
    "/ready",
    response_model=ReadinessResponse,
    summary="Check application readiness",
)
def readiness_check() -> ReadinessResponse:
    """Confirm that the application is ready to receive traffic."""

    return ReadinessResponse(status="ready")