# Specula

[![CI](https://github.com/julian-debugs/Specula/actions/workflows/ci.yml/badge.svg)](https://github.com/julian-debugs/Specula/actions/workflows/ci.yml)

> *Specula* (Latin): lookout, watchtower.

Specula is a self-hosted information monitor for arbitrary topics. You send your Telegram bot `/monitor quantum computing`; Specula then searches open sources on a schedule, filters for relevance using embeddings and an LLM, and delivers a concise digest.

**Status:** Early development. Monitors can be managed and run through the API, which collects matching Hacker News stories in Postgres. Relevance filtering, LLM assessment and Telegram delivery follow along the [roadmap](#roadmap).

## Overview

- **n8n** handles orchestration: Telegram trigger, scheduling, API calls and digest delivery.
- **FastAPI** holds all testable logic: monitors, article retrieval, relevance filtering and LLM assessment.
- **Postgres + pgvector** stores articles, embeddings and assessments.
- **Ollama** provides local embeddings (`nomic-embed-text`).
- **LLM providers** are interchangeable (OpenAI-compatible) with a fallback chain: OpenRouter free-tier models by default, local Ollama as a fallback, Claude optional.

The whole stack runs locally with Docker Compose. The default configuration uses only free-tier and local models.

## Architecture

```
Telegram ──► n8n ──► FastAPI ──► Postgres (pgvector)
               ▲         │  ├──► Sources (Hacker News; later Google News RSS, arXiv)
               │         │  ├──► Ollama (embeddings)
               └─digest──┘  └──► LLM providers (OpenRouter → Groq/Gemini → Ollama)
```

### API endpoints

| Method | Path | Purpose | Status |
|---|---|---|---|
| POST | `/monitors` | Create a monitor from a topic and optional search terms (LLM-derived terms in M2) | available |
| GET | `/monitors` | List monitors | available |
| DELETE | `/monitors/{id}` | Delete a monitor and its articles | available |
| POST | `/monitors/{id}/run` | Fetch and store new articles (filtering and assessment in M2) | available |
| GET | `/monitors/{id}/digest` | Return the rendered digest | planned |

All endpoints except `/health` require an `X-API-Key` header. The API is reachable only inside the Docker network.

### Data model

`monitors` and `articles` exist today. M2 adds a `vector` embedding per article and `assessments` (kept separate from articles so that models can be compared); `digests` follow later. Migrations are managed with Alembic and applied when the API container starts.

### Reliability

A failing source request is logged and reported in the run result without aborting the run. Planned:

- LLM responses are validated with Pydantic and retried once on failure.
- HTTP 429 responses trigger the provider fallback chain.
- Failed articles are skipped and reported in the digest.
- Structured JSON logging of duration, token usage, model and errors per run.

## Getting started

```bash
cp .env.example .env      # set passwords, API keys and the Telegram bot token
docker compose up
```

`.env` needs at least `POSTGRES_PASSWORD` and `SPECULA_API_KEY`. The API is not published to the host, so call it from inside its container:

```bash
docker compose exec api python -c "
import httpx
from app.config import settings
api = httpx.Client(base_url='http://localhost:8000', headers={'X-API-Key': settings.specula_api_key}, timeout=60)
monitor = api.post('/monitors', json={'topic': 'quantum computing'}).json()
print(api.post(f'/monitors/{monitor[\"id\"]}/run').json())
"
```

Every instance uses its own credentials; none are stored in the repository. Access to the bot is restricted through `TELEGRAM_ALLOWED_CHAT_IDS` (comma-separated).

## Roadmap

- [x] **M1 Foundation:** Compose stack, FastAPI, database with Alembic, Hacker News retrieval, tests, CI
- [ ] **M2 Intelligence:** embeddings, relevance pre-filter, provider interface with fallback, assessment and summarisation
- [ ] **M3 Orchestration:** n8n workflows (schedule, digest via Telegram), end-to-end demo
- [ ] **M4 Evaluation:** labelled evaluation set (about 30 articles), precision/recall, model comparison, logging
- [ ] **M5 Extensions:** semantic deduplication, Google News RSS and arXiv, `/monitor` and `/list` via Telegram, Claude as a provider

## Repository layout

```
specula/
├── api/                 FastAPI application and tests
├── n8n/workflows/       exported workflows (without credentials)
├── eval/                evaluation set and scripts
├── docs/                design decisions
├── docker-compose.yml
└── .env.example
```

## Development

```bash
cd api
pip install -e ".[dev]"
ruff check .
pytest
```

Database tests need an empty Postgres database and are skipped unless `TEST_DATABASE_URL` is set. Its tables are dropped after every test, so never point it at real data:

```bash
docker compose up -d db
docker compose exec db createdb -U specula specula_test
export TEST_DATABASE_URL=postgresql+psycopg://specula:<POSTGRES_PASSWORD>@localhost:5432/specula_test
```

## License

[MIT](LICENSE)
