from __future__ import annotations

from pydantic import BaseModel, Field


class TaskCreate(BaseModel):
    goal: str = Field(min_length=1, max_length=20_000)


class TaskOut(BaseModel):
    id: str
    goal: str
    status: str
    result: dict | None = None
    error: str | None = None


class MemoryOut(BaseModel):
    id: str
    task_id: str | None
    kind: str
    content: str
    created_at: str

