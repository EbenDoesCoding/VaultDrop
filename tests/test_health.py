from fastapi.testclient import TestClient

from src import main

client = TestClient(main.app)


def test_health(monkeypatch):
    monkeypatch.setattr(main, "is_db_up", lambda: True)
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_health_db_down(monkeypatch):
    monkeypatch.setattr(main, "is_db_up", lambda: False)
    r = client.get("/health")
    assert r.status_code == 503
    assert r.json() == {"status": "unavailable"}
