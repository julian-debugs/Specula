# Specula

[![CI](https://github.com/julian-debugs/Specula/actions/workflows/ci.yml/badge.svg)](https://github.com/julian-debugs/Specula/actions/workflows/ci.yml)

> *Specula* (Latin): lookout, watchtower.

Specula is a self-hosted information monitor for arbitrary topics. You send your Telegram bot `/monitor quantum computing`; Specula then searches open sources on a schedule, filters for relevance using embeddings and an LLM, and delivers a concise digest.

**Status:** Early development. The API skeleton is in place; the monitoring pipeline is being built along the [roadmap](#roadmap).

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

### API endpoints (planned)

| Method | Path | Purpose |
|---|---|---|
| POST | `/monitors` | Create a monitor; the LLM derives search terms and a relevance description |
| GET | `/monitors` | List monitors |
| DELETE | `/monitors/{id}` | Delete a monitor |
| POST | `/monitors/{id}/run` | Fetch, filter, assess and store articles |
| GET | `/monitors/{id}/digest` | Return the rendered digest |

All endpoints except `/health` require an `X-API-Key` header. The API is reachable only inside the Docker network.

### Data model (planned)

`monitors`, `articles` (with a `vector` embedding), `assessments` (kept separate from articles so that models can be compared) and `digests`. Migrations are managed with Alembic.

### Reliability (planned)

- LLM responses are validated with Pydantic and retried once on failure.
- HTTP 429 responses trigger the provider fallback chain.
- Failed articles are skipped and reported in the digest; a single failure never aborts a run.
- Structured JSON logging of duration, token usage, model and errors per run.

## Getting started

```bash
cp .env.example .env      # set passwords, API keys and the Telegram bot token
docker compose up
```

Every instance uses its own credentials; none are stored in the repository. Access to the bot is restricted through `TELEGRAM_ALLOWED_CHAT_IDS` (comma-separated).

## Roadmap

- [ ] **M1 Foundation:** Compose stack, FastAPI, database with Alembic, Hacker News retrieval, tests, CI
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

## License

[MIT](LICENSE)
