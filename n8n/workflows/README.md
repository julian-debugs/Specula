# n8n workflows

Exported workflows (JSON) are stored here. They are planned for M3:

- **digest-schedule:** on a cron schedule, calls `POST /monitors/{id}/run` and `GET /monitors/{id}/digest` for every active monitor and sends the result via Telegram.
- **telegram-commands:** Telegram trigger for `/monitor`, `/list` and `/stop`, restricted by the allowlist in `TELEGRAM_ALLOWED_CHAT_IDS`.

Exports must not contain credentials. Secrets are read from `.env`.
