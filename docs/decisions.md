# Design decisions

| Area | Decision | Rationale |
|---|---|---|
| Scope | Topic-agnostic: a monitor's topic is data, not code | New topics require no code changes |
| Separation of concerns | n8n orchestrates, FastAPI holds the logic | Business logic stays testable and versioned |
| Database | Postgres with pgvector | Embeddings serve the relevance pre-filter and later deduplication |
| LLM access | OpenAI-compatible provider interface with fallback; OpenRouter free tier by default, Ollama locally, Claude optional | No vendor lock-in, no paid service required |
| Sources | Fixed set of open, searchable sources, starting with Hacker News; the LLM only generates search terms | Every result is traceable to a real source. Reddit is excluded because of API restrictions |
| Access control | Telegram chat ID allowlist, API key header, API not exposed publicly | Only authorised users can trigger runs |
| Deployment | Local, via Docker Compose | Reproducible setup, data stays on the host |
