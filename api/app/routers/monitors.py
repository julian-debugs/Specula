from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import Monitor
from app.pipeline import run_monitor
from app.schemas import MonitorCreate, MonitorRead, RunResult
from app.security import require_api_key
from app.sources import Source
from app.sources.registry import get_sources

router = APIRouter(prefix="/monitors", tags=["monitors"], dependencies=[Depends(require_api_key)])

SessionDep = Annotated[Session, Depends(get_session)]
SourcesDep = Annotated[list[Source], Depends(get_sources)]


def get_monitor(monitor_id: int, session: SessionDep) -> Monitor:
    monitor = session.get(Monitor, monitor_id)
    if monitor is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "monitor not found")
    return monitor


MonitorDep = Annotated[Monitor, Depends(get_monitor)]


@router.post("", response_model=MonitorRead, status_code=status.HTTP_201_CREATED)
def create_monitor(data: MonitorCreate, session: SessionDep) -> Monitor:
    monitor = Monitor(topic=data.topic, search_terms=data.search_terms or [data.topic])
    session.add(monitor)
    session.commit()
    return monitor


@router.get("", response_model=list[MonitorRead])
def list_monitors(session: SessionDep) -> list[Monitor]:
    return list(session.scalars(select(Monitor).order_by(Monitor.id)))


@router.delete("/{monitor_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_monitor(monitor: MonitorDep, session: SessionDep) -> None:
    session.delete(monitor)
    session.commit()


@router.post("/{monitor_id}/run", response_model=RunResult)
def run(monitor: MonitorDep, session: SessionDep, sources: SourcesDep) -> RunResult:
    return run_monitor(session, monitor, sources)
