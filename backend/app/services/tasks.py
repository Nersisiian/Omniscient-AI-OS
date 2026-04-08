from __future__ import annotations

import logging

from sqlalchemy.orm import Session

from app.core.security import generate_id
from app.models.task import Task
from app.tasks.worker import enqueue_task

logger = logging.getLogger(__name__)


def create_and_enqueue_task(*, db: Session, goal: str) -> Task:
    task_id = generate_id("task")
    task = Task(id=task_id, goal=goal, status="queued")
    db.add(task)
    db.commit()

    logger.info("task created id=%s", task_id)
    enqueue_task(task_id=task_id, goal=goal)
    logger.info("task enqueued id=%s", task_id)
    return task

