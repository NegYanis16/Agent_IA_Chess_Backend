import os
from dotenv import load_dotenv
from loguru import logger

# Charger les variables d'environnement
load_dotenv()  # Charge .env depuis la racine du projet
load_dotenv(".env.local", override=True)  # Écrase avec .env.local si présent
# Variables d'environnement
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
MODEL_PATH = os.getenv("MODEL_PATH", "models")
DATABASE_URL = os.getenv("DATABASE_URL")
API_LOG_FILE = os.getenv("API_LOG_FILE", "logs/api.log")

# Application
APP_NAME = os.getenv("APP_NAME", "chess-agent-backend")
APP_ENV = os.getenv("APP_ENV", "dev")
APP_VERSION = os.getenv("APP_VERSION", "0.1.0")
API_V1_PREFIX = os.getenv("API_V1_PREFIX", "/api/v1")
# Origines autorisées par le CORS, séparées par des virgules
CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:4200").split(",")
    if origin.strip()
]


# Configuration du logger
format_config = {
    "format": "{time:YYYY-MM-DD at HH:mm:ss} | {level} | {message}",
}

logger.add(API_LOG_FILE, rotation="10 MB", retention="7 days", level=LOG_LEVEL, **format_config)
