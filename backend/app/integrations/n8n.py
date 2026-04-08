from __future__ import annotations

"""
n8n integration notes:
- n8n can trigger tasks via a webhook that POSTs to /task
- For production, add auth + request signing and IP allowlists
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.schemas import TaskCreate, TaskOut
from app.core.db import get_db
from app.services.tasks import create_and_enqueue_task

router = APIRouter(prefix="/integrations/n8n", tags=["integrations"])


@router.post("/webhook", response_model=TaskOut)
def n8n_webhook(payload: TaskCreate, db: Session = Depends(get_db)):
    task = create_and_enqueue_task(db=db, goal=payload.goal)
    return TaskOut(id=task.id, goal=task.goal, status=task.status, result=task.result, error=task.error)

