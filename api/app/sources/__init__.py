"""Article sources. Each source turns a search term into a list of articles."""

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol


@dataclass(frozen=True)
class FetchedArticle:
    source: str
    external_id: str
    title: str
    url: str
    text: str | None
    published_at: datetime


class SourceError(Exception):
    """A source could not be queried or returned an unexpected response."""


class Source(Protocol):
    name: str

    def search(self, term: str, since: datetime) -> list[FetchedArticle]: ...
