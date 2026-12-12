import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.main import app

client = TestClient(app)


def test_health_is_open():
    assert client.get("/health").json() == {"status": "ok"}


@pytest.mark.parametrize("headers", [{}, {"X-API-Key": "wrong"}])
def test_monitors_requires_api_key(headers):
    assert client.get("/monitors", headers=headers).status_code == 401


def test_unconfigured_key_rejects_all_requests(monkeypatch):
    monkeypatch.setattr(settings, "specula_api_key", "")
    assert client.get("/monitors").status_code == 401
