from fastapi import Depends, FastAPI, HTTPException

from app.security import require_api_key

app = FastAPI(title="Specula", version="0.0.1")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


# Placeholder for M1/M2: the endpoint is protected but not yet implemented.
@app.get("/monitors", dependencies=[Depends(require_api_key)])
def list_monitors() -> None:
    raise HTTPException(501, "not implemented")
