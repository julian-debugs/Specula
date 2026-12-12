"""Hacker News stories via the public Algolia search API (no key required)."""

from datetime import UTC, datetime

import httpx

from app.sources import FetchedArticle, SourceError

ITEM_URL = "https://news.ycombinator.com/item?id="


class HackerNewsSource:
    name = "hackernews"

    def __init__(self, client: httpx.Client, max_results: int) -> None:
        self._client = client
        self._max_results = max_results

    def search(self, term: str, since: datetime) -> list[FetchedArticle]:
        params = {
            "query": term,
            "tags": "story",
            "numericFilters": f"created_at_i>{int(since.timestamp())}",
            "hitsPerPage": self._max_results,
        }
        try:
            response = self._client.get("search_by_date", params=params)
            response.raise_for_status()
            return [self._parse(hit) for hit in response.json()["hits"] if hit.get("title")]
        except (httpx.HTTPError, ValueError, KeyError, TypeError) as error:
            raise SourceError(f"{self.name}: request for '{term}' failed") from error

    def _parse(self, hit: dict) -> FetchedArticle:
        item_id = str(hit["objectID"])
        return FetchedArticle(
            source=self.name,
            external_id=item_id,
            title=hit["title"],
            # Ask HN and similar posts have no external link
            url=hit.get("url") or ITEM_URL + item_id,
            text=hit.get("story_text"),
            published_at=datetime.fromtimestamp(hit["created_at_i"], tz=UTC),
        )
