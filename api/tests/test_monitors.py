from datetime import UTC, datetime

from sqlalchemy import func, select

from app.main import app
from app.models import Article
from app.sources import FetchedArticle, SourceError
from app.sources.registry import get_sources


class FakeSource:
    name = "fake"

    def search(self, term, since):
        if term == "broken":
            raise SourceError("fake: request for 'broken' failed")
        now = datetime.now(UTC)
        return [FetchedArticle("fake", "1", "Title", "https://a.test", None, now)]


def article_count(session) -> int:
    return session.scalar(select(func.count()).select_from(Article))


def test_create_list_and_delete(client):
    created = client.post("/monitors", json={"topic": "  Quantum computing "})
    assert created.status_code == 201
    assert created.json()["topic"] == "Quantum computing"
    assert created.json()["search_terms"] == ["Quantum computing"]
    assert [m["id"] for m in client.get("/monitors").json()] == [created.json()["id"]]

    assert client.delete(f"/monitors/{created.json()['id']}").status_code == 204
    assert client.get("/monitors").json() == []


def test_blank_topic_is_rejected(client):
    assert client.post("/monitors", json={"topic": "   "}).status_code == 422


def test_unknown_monitor(client):
    assert client.delete("/monitors/999").status_code == 404
    assert client.post("/monitors/999/run").status_code == 404


def test_run_stores_each_article_once_and_survives_errors(client, session):
    app.dependency_overrides[get_sources] = lambda: [FakeSource()]
    body = {"topic": "Test", "search_terms": ["first", "broken", "second"]}
    monitor_id = client.post("/monitors", json=body).json()["id"]

    first = client.post(f"/monitors/{monitor_id}/run").json()
    second = client.post(f"/monitors/{monitor_id}/run").json()

    assert (first["fetched"], first["stored"], len(first["errors"])) == (1, 1, 1)
    assert (second["fetched"], second["stored"]) == (1, 0)
    assert article_count(session) == 1

    client.delete(f"/monitors/{monitor_id}")
    assert article_count(session) == 0
