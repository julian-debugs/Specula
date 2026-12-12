from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Topic = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
SearchTerm = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class MonitorCreate(BaseModel):
    topic: Topic
    # Without explicit terms the topic itself is used as the query
    search_terms: list[SearchTerm] = Field(default_factory=list, max_length=10)


class MonitorRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    topic: str
    search_terms: list[str]
    created_at: datetime


class RunResult(BaseModel):
    fetched: int
    stored: int
    errors: list[str]
