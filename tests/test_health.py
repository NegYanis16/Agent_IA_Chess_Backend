from fastapi.testclient import TestClient

from app.core import config
from app.main import app

client = TestClient(app)


def test_healthcheck_returns_ok():
    response = client.get(f"{config.API_V1_PREFIX}/healthcheck")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": config.APP_NAME,
        "version": config.APP_VERSION,
        "environment": config.APP_ENV,
    }


def test_root_returns_hello_world():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "Hello World"}


def test_cors_allows_frontend_origin():
    origin = config.CORS_ORIGINS[0]
    response = client.options(
        f"{config.API_V1_PREFIX}/healthcheck",
        headers={"Origin": origin, "Access-Control-Request-Method": "GET"},
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == origin


def test_cors_rejects_unknown_origin():
    response = client.options(
        f"{config.API_V1_PREFIX}/healthcheck",
        headers={"Origin": "http://site-inconnu.example", "Access-Control-Request-Method": "GET"},
    )

    assert "access-control-allow-origin" not in response.headers
