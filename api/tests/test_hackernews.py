from datetime import UTC, datetime

import httpx
import pytest

from app.sources import SourceError
from app.sources.hackernews import HackerNewsSource

SINCE = datetime(2026, 1, 1, tzinfo=UTC)


def source(handler) -> HackerNewsSource:
    client = httpx.Client(base_url="https://hn.test/api", transport=httpx.MockTransport(handler))
    return HackerNewsSource(client, max_results=5)


def test_parses_hits_and_sends_query():
    seen = {}

    def handler(request):
        seen.update(request.url.params)
        hits = [
            {
                "objectID": "1",
                "title": "Linked",
                "url": "https://a.test",
                "created_at_i": 1_800_000,
            },
            {"objectID": "2", "title": "Ask HN", "story_text": "Body", "created_at_i": 1_800_000},
            {"objectID": "3", "title": None, "created_at_i": 1_800_000},
        ]
        return httpx.Response(200, json={"hits": hits})

    linked, ask = source(handler).search("quantum", SINCE)

    assert seen["query"] == "quantum"
    assert seen["numericFilters"] == f"created_at_i>{int(SINCE.timestamp())}"
    assert linked.url == "https://a.test"
    assert ask.url == "https://news.ycombinator.com/item?id=2"
    assert ask.text == "Body"
    assert ask.published_at.tzinfo is UTC


@pytest.mark.parametrize(
    "response",
    [
        httpx.Response(429),
        httpx.Response(200, text="not json"),
        httpx.Response(200, json={"unexpected": []}),
    ],
)
def test_bad_responses_raise_source_error(response):
    with pytest.raises(SourceError):
        source(lambda request: response).search("quantum", SINCE)
