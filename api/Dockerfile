FROM python:3.12-slim
WORKDIR /srv
COPY pyproject.toml .
COPY app ./app
RUN pip install --no-cache-dir . && useradd --system specula
COPY alembic.ini .
COPY migrations ./migrations
USER specula
# Apply pending migrations before the API starts
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port 8000"]
