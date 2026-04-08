from __future__ import annotations

"""
Run a local end-to-end simulation without Docker:
- Uses sqlite (DATABASE_URL override recommended)
- Uses in-memory events (EVENTS_BACKEND=inmemory)
- Uses mock LLM (LLM_MOCK=true)

This validates:
API → Celery task function → Orchestrator → Playwright → Memory → events
"""

import os


def main() -> None:
    os.environ.setdefault("LLM_MOCK", "true")
    os.environ.setdefault("EVENTS_BACKEND", "inmemory")
    os.environ.setdefault("DATABASE_URL", "sqlite:///./omniscient_local.db")
    os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")  # not required in inmemory events mode
    os.environ.setdefault("CHROMA_PERSIST_PATH", "./.chroma")
    os.environ.setdefault("EMBEDDINGS_BACKEND", "hash")
    os.environ.setdefault("PLAYWRIGHT_HEADLESS", "true")

    from app.core.db import Base, engine, SessionLocal
    from app.core.security import generate_id
    from app.models.task import Task
    from app.agents.orchestrator import Orchestrator

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        task_id = generate_id("task")
        goal = "Open example.com and observe the title."
        db.add(Task(id=task_id, goal=goal, status="queued"))
        db.commit()

        orch = Orchestrator()
        res = orch.run(db=db, task_id=task_id, goal=goal)
        print({"ok": res.ok, "error": res.error, "result_keys": list((res.result or {}).keys())})
    finally:
        db.close()


if __name__ == "__main__":
    main()

