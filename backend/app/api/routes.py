from __future__ import annotations

import datetime as dt
import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.api.schemas import MemoryOut, TaskCreate, TaskOut
from app.core.db import get_db
from app.models.memory import MemoryRecord
from app.models.task import Task
from app.services.tasks import create_and_enqueue_task

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/health")
def health():
    return {"ok": True}


@router.post("/task", response_model=TaskOut)
def create_task(payload: TaskCreate, db: Session = Depends(get_db)):
    try:
        task = create_and_enqueue_task(db=db, goal=payload.goal)
    except Exception:
        logger.exception("failed to create/enqueue task")
        raise HTTPException(status_code=500, detail="Failed to enqueue task")
    return TaskOut(id=task.id, goal=task.goal, status=task.status, result=task.result, error=task.error)


@router.get("/task/{task_id}", response_model=TaskOut)
def get_task(task_id: str, db: Session = Depends(get_db)):
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskOut(id=task.id, goal=task.goal, status=task.status, result=task.result, error=task.error)


@router.get("/memory", response_model=list[MemoryOut])
def list_memory(limit: int = 100, db: Session = Depends(get_db)):
    limit = max(1, min(limit, 500))
    rows = db.execute(select(MemoryRecord).order_by(desc(MemoryRecord.created_at)).limit(limit)).scalars().all()
    out: list[MemoryOut] = []
    for r in rows:
        out.append(
            MemoryOut(
                id=r.id,
                task_id=r.task_id,
                kind=r.kind,
                content=r.content,
                created_at=r.created_at.isoformat(),
            )
        )
    return out

