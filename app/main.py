"""Point d'entrée de l'API FastAPI."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from app.api.v1.router import api_router
from app.core import config


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Démarrage de {} v{} (env={})", config.APP_NAME, config.APP_VERSION, config.APP_ENV)
    logger.info("Origines CORS autorisées : {}", config.CORS_ORIGINS)
    yield
    logger.info("Arrêt de {}", config.APP_NAME)


app = FastAPI(
    title="Chess Agent API",
    description="Agent IA d'entraînement aux ouvertures d'échecs (POC FFE).",
    version=config.APP_VERSION,
    lifespan=lifespan,
)

# Le front Angular tourne sur une autre origine (localhost:4200 en dev).
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=config.API_V1_PREFIX)


@app.get("/", tags=["root"])
def root() -> dict[str, str]:
    return {"message": "Hello World"}
