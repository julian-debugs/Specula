from fastapi import FastAPI

from app.routers import monitors

app = FastAPI(title="Specula", version="0.1.0")
app.include_router(monitors.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
