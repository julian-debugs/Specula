import os
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_session
from app.main import app

API_KEY = "test-key"


@pytest.fixture(autouse=True)
def api_key(monkeypatch):
    monkeypatch.setattr(settings, "specula_api_key", API_KEY)


@pytest.fixture
def alembic_config():
    """Migrated, empty database. Everything in it is dropped after the test."""
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        # Skipping is fine on a laptop, but CI must never pass without the database tests
        if os.getenv("CI"):
            pytest.fail("TEST_DATABASE_URL is not set")
        pytest.skip("TEST_DATABASE_URL is not set")
    config = Config(Path(__file__).parents[1] / "alembic.ini")
    config.attributes["url"] = url
    command.upgrade(config, "head")
    yield config
    command.downgrade(config, "base")


@pytest.fixture
def session(alembic_config):
    engine = create_engine(alembic_config.attributes["url"])
    with Session(engine) as session:
        yield session
    engine.dispose()


@pytest.fixture
def client(session):
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app, headers={"X-API-Key": API_KEY})
    app.dependency_overrides.clear()
