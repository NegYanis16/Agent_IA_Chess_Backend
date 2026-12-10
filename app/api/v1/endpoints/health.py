"""Route de vérification de l'état du service."""

from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

from app.core import config

router = APIRouter(tags=["health"])


class HealthResponse(BaseModel):
    status: Literal["ok"]
    service: str
    version: str
    environment: str


@router.get("/healthcheck", response_model=HealthResponse)
def healthcheck() -> HealthResponse:
    """Indique que l'API répond. L'état de MongoDB et Milvus y sera ajouté plus tard."""
    return HealthResponse(
        status="ok",
        service=config.APP_NAME,
        version=config.APP_VERSION,
        environment=config.APP_ENV,
    )
