from collections.abc import Iterator

import httpx

from app.config import settings
from app.sources import Source
from app.sources.hackernews import HackerNewsSource


def get_sources() -> Iterator[list[Source]]:
    with httpx.Client(base_url=settings.hn_api_url, timeout=10) as client:
        yield [HackerNewsSource(client, settings.hn_max_results)]
