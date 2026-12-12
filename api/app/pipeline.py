"""One monitor run: fetch from all sources and store what is new."""

import logging
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models import Article, Monitor
from app.schemas import RunResult
from app.sources import FetchedArticle, Source, SourceError

logger = logging.getLogger(__name__)


def run_monitor(session: Session, monitor: Monitor, sources: list[Source]) -> RunResult:
    since = datetime.now(UTC) - timedelta(days=settings.hn_lookback_days)
    monitor_id, terms = monitor.id, list(monitor.search_terms)
    # Do not keep a transaction open while waiting for the network
    session.commit()

    found: dict[tuple[str, str], FetchedArticle] = {}
    errors: list[str] = []
    for source in sources:
        for term in terms:
            try:
                for article in source.search(term, since):
                    found[(article.source, article.external_id)] = article
            except SourceError as error:
                # One failing request must not abort the whole run
                logger.warning("%s", error, exc_info=True)
                errors.append(str(error))

    # Locking the monitor serialises concurrent runs, so inserts cannot collide
    session.execute(select(Monitor.id).where(Monitor.id == monitor_id).with_for_update()).one()
    stored = select(Article.source, Article.external_id).where(Article.monitor_id == monitor_id)
    known = {(row.source, row.external_id) for row in session.execute(stored)}
    new = [article for key, article in found.items() if key not in known]
    session.add_all(Article(monitor_id=monitor_id, **vars(article)) for article in new)
    session.commit()
    return RunResult(fetched=len(found), stored=len(new), errors=errors)
