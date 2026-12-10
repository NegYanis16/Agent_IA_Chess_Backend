# Agent IA Chess — Backend

Backend de l'agent IA d'entraînement aux ouvertures d'échecs, réalisé comme POC pour la Fédération Française des Échecs (FFE).

L'agent accompagne les jeunes joueurs sur les ouvertures. Il identifie la position en cours (FEN), propose les coups issus de la théorie (Lichess), donne le contexte de l'ouverture, suggère des vidéos explicatives (YouTube) et évalue la position avec Stockfish lorsque la partie sort de la théorie.

> **État actuel : étape 1, le socle.** L'API FastAPI tourne dans Docker et expose une route de healthcheck. Les autres briques (LangGraph, MongoDB, Milvus, Stockfish, Lichess, YouTube) seront ajoutées étape par étape.

## Stack

| Brique | Rôle | Statut |
|---|---|---|
| FastAPI + Uvicorn | API REST | ✅ en place |
| loguru + python-dotenv | Logs et configuration | ✅ en place |
| Docker / Docker Compose | Exécution locale et démo | ✅ en place |
| LangGraph | Orchestration de l'agent | à venir |
| MongoDB | Persistance (sessions, parties) | à venir |
| Milvus | Recherche vectorielle (RAG) | à venir |
| Stockfish, API Lichess, API YouTube | Outils de l'agent | à venir |

Le frontend Angular est dans un dépôt séparé : **Agent_IA_Chess_Frontend**.

## Prérequis

- [Docker Desktop](https://www.docker.com/products/docker-desktop/), avec Docker Compose 2.24 ou plus récent.
- Pour développer sans Docker : [uv](https://docs.astral.sh/uv/), le gestionnaire de projets Python. Il installe lui-même Python 3.12 pour ce projet.

## Démarrage rapide (Docker)

```powershell
# 1. Créer le fichier de configuration local
Copy-Item .env.example .env        # sous Linux/macOS : cp .env.example .env

# 2. Construire et lancer
docker compose up --build -d

# 3. Vérifier (le statut doit être "healthy")
docker compose ps
curl.exe http://localhost:8000/api/v1/healthcheck
```

La documentation interactive de l'API (Swagger) est ensuite disponible sur http://localhost:8000/docs.

Autres commandes utiles :

```powershell
docker compose logs -f backend     # suivre les logs
docker compose down                # arrêter (ajouter -v pour supprimer le volume des logs)
```

En développement, le dossier `app/` est monté dans le conteneur et Uvicorn recharge le code à chaque modification. Il n'y a pas besoin de reconstruire l'image.

## Développement local (sans Docker)

```powershell
uv sync                                        # crée le .venv (Python 3.12) et installe les dépendances
uv run uvicorn app.main:app --reload           # lance l'API sur http://localhost:8000
uv run pytest                                  # lance les tests
```

## Routes

| Méthode | Route | Description |
|---|---|---|
| `GET` | `/` | Hello World |
| `GET` | `/api/v1/healthcheck` | État du service : `{"status": "ok", "service": ..., "version": ..., "environment": ...}` |
| `GET` | `/docs` | Documentation Swagger générée par FastAPI |

## Configuration

La configuration est lue depuis les variables d'environnement, chargées depuis le fichier `.env` (voir [`.env.example`](.env.example)). Un fichier `.env.local` facultatif peut écraser ces valeurs pour des réglages personnels. Aucun de ces deux fichiers n'est versionné.

| Variable | Défaut | Rôle |
|---|---|---|
| `BACKEND_PORT` | `8000` | Port exposé sur la machine hôte par Docker Compose |
| `APP_NAME` | `chess-agent-backend` | Nom du service |
| `APP_ENV` | `dev` | Environnement (`dev` ou `prod`) |
| `APP_VERSION` | `0.1.0` | Version de l'API |
| `API_V1_PREFIX` | `/api/v1` | Préfixe des routes de l'API |
| `CORS_ORIGINS` | `http://localhost:4200` | Origines autorisées (séparées par des virgules) |
| `LOG_LEVEL` | `INFO` | Niveau de log loguru, en majuscules |
| `API_LOG_FILE` | `logs/api.log` | Fichier de log (rotation à 10 Mo, conservation 7 jours) |

Si le port 8000 est déjà pris sur ta machine, il suffit de changer `BACKEND_PORT` dans `.env`.

## Structure du projet

```
├── app/
│   ├── main.py                  # application FastAPI, CORS, routers
│   ├── core/config.py           # variables d'environnement et logger
│   └── api/v1/
│       ├── router.py            # regroupe les routes v1
│       └── endpoints/health.py  # GET /api/v1/healthcheck
├── tests/                       # tests pytest
├── Dockerfile                   # build multi-stage (builder uv → runtime léger)
├── docker-compose.yml
├── .env.example
├── pyproject.toml / uv.lock     # dépendances (versions figées)
└── .python-version              # Python 3.12
```

## Image Docker

Le `Dockerfile` est construit en deux étapes pour garder une image finale légère :

1. **builder** : installe les dépendances avec uv dans un environnement virtuel, en suivant exactement les versions de `uv.lock`.
2. **runtime** : repart d'une image `python:3.12.16-slim-trixie` vierge et n'y copie que l'environnement virtuel et le code. L'image ne contient ni uv ni cache de téléchargement, et l'application tourne avec un utilisateur non-root.
