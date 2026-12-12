from fastapi.testclient import TestClient

from app.api import health
from app.main import app

client = TestClient(app)


def test_health_ok_when_database_answers(monkeypatch):
    monkeypatch.setattr(health, "database_is_up", lambda: True)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_health_reports_database_down(monkeypatch):
    monkeypatch.setattr(health, "database_is_up", lambda: False)
    response = client.get("/health")
    assert response.status_code == 503
    assert response.json() == {"status": "degraded", "database": "unavailable"}


def test_landing_page_is_allowed_to_call_the_api(monkeypatch):
    monkeypatch.setattr(health, "database_is_up", lambda: True)
    response = client.get("/health", headers={"Origin": "http://localhost:3000"})
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"
