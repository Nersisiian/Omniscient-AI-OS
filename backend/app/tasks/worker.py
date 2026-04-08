from __future__ import annotations

import datetime as dt
import logging

from celery import Celery
from tenacity import retry, stop_after_attempt, wait_exponential_jitter

from app.agents.orchestrator import Orchestrator
from app.core.config import settings
from app.core.db import SessionLocal
from app.models.task import Task

logger = logging.getLogger(__name__)

celery_app = Celery(
    "omniscient",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

celery_app.conf.update(
    task_default_queue="omniscient",
    task_routes={"app.tasks.worker.run_task": {"queue": "omniscient"}},
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)


def enqueue_task(*, task_id: str, goal: str) -> None:
    if settings.task_execution_mode == "inline":
        run_task_impl(task_id=task_id, goal=goal)
        return
    run_task.delay(task_id=task_id, goal=goal)


def run_task_impl(*, task_id: str, goal: str) -> dict:
    db = SessionLocal()
    try:
        task: Task | None = db.get(Task, task_id)
        if not task:
            return {"ok": False, "error": "Task not found"}

        orch = Orchestrator()
        res = orch.run(db=db, task_id=task_id, goal=goal)
        return {"ok": res.ok, "result": res.result, "error": res.error, "ts": dt.datetime.now(dt.timezone.utc).isoformat()}
    except Exception as e:
        logger.exception("task failed")
        task = db.get(Task, task_id)
        if task:
            task.status = "failed"
            task.error = str(e)
            db.commit()
        raise
    finally:
        db.close()


@celery_app.task(name="app.tasks.worker.run_task")
@retry(stop=stop_after_attempt(2), wait=wait_exponential_jitter(initial=2, max=15))
def run_task(*, task_id: str, goal: str) -> dict:
    return run_task_impl(task_id=task_id, goal=goal)

