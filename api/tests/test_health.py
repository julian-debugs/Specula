import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def api_key(monkeypatch):
    monkeypatch.setattr(settings, "specula_api_key", "test-key")


def test_health_is_open():
    assert client.get("/health").json() == {"status": "ok"}


def test_monitors_requires_api_key():
    assert client.get("/monitors").status_code == 401


def test_monitors_with_key_reaches_stub():
    r = client.get("/monitors", headers={"X-API-Key": "test-key"})
    assert r.status_code == 501


def test_unconfigured_key_rejects_all_requests(monkeypatch):
    monkeypatch.setattr(settings, "specula_api_key", "")
    assert client.get("/monitors").status_code == 401
