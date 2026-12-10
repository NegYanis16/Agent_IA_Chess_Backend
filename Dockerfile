# Build en deux étapes pour une image finale légère.
# Versions figées pour la reproductibilité : Python 3.12.16 (Debian trixie) et uv 0.9.22.
# Une seule variable pour que les deux étapes utilisent exactement la même base Python.
ARG PYTHON_VERSION=3.12.16

# ---------- Étape 1 : builder — installe les dépendances dans un venv ----------
FROM python:${PYTHON_VERSION}-slim-trixie AS builder

COPY --from=ghcr.io/astral-sh/uv:0.9.22 /uv /bin/uv

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    UV_PROJECT_ENVIRONMENT=/app/.venv

WORKDIR /app

# Le cache uv est monté seulement pendant le build : il accélère les rebuilds
# sans jamais être écrit dans l'image.
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-install-project


# ---------- Étape 2 : runtime — uniquement Python, le venv et le code ----------
FROM python:${PYTHON_VERSION}-slim-trixie AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

# Utilisateur non-root ; le dossier logs/ reçoit le fichier de log loguru
RUN useradd --create-home --uid 1000 appuser \
    && mkdir -p /app/logs \
    && chown -R appuser:appuser /app/logs

# Un venv n'est pas déplaçable : il doit garder le même chemin (/app/.venv)
# et la même base Python que dans le builder.
COPY --from=builder /app/.venv /app/.venv
COPY app ./app

USER appuser

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
