from __future__ import annotations

import datetime as dt
import logging
from dataclasses import dataclass
from typing import Any

from sqlalchemy.orm import Session

from app.agents.planner import PlannerAgent
from app.agents.executor import ExecutorAgent
from app.agents.critic import CriticAgent
from app.agents.learner import LearnerAgent
from app.core.events import Event, publish_event_sync
from app.core.security import generate_id
from app.memory.long_term import add_memory, retrieve_similar
from app.models.task import Task

logger = logging.getLogger(__name__)


@dataclass
class OrchestratorResult:
    ok: bool
    result: dict[str, Any] | None = None
    error: str | None = None


class Orchestrator:
    def __init__(self) -> None:
        self.planner = PlannerAgent()
        self.executor = ExecutorAgent()
        self.critic = CriticAgent()
        self.learner = LearnerAgent()

    def _ts(self) -> str:
        return dt.datetime.now(dt.timezone.utc).isoformat()

    def run(self, *, db: Session, task_id: str, goal: str) -> OrchestratorResult:
        task: Task | None = db.get(Task, task_id)
        if not task:
            return OrchestratorResult(ok=False, error="Task not found")

        task.status = "running"
        db.commit()

        memories = retrieve_similar(query=goal, n_results=5)
        self._publish_sync(Event(type="task.memories", task_id=task_id, ts=self._ts(), payload={"memories": memories}))

        plan = self.planner.make_plan(goal=goal, memories=memories)
        self._publish_sync(Event(type="task.plan", task_id=task_id, ts=self._ts(), payload={"plan": plan}))

        critic0 = self.critic.review_plan(goal=goal, plan=plan)
        self._publish_sync(Event(type="task.critic.plan", task_id=task_id, ts=self._ts(), payload=critic0))
        if critic0.get("verdict") == "halt":
            task.status = "failed"
            task.error = critic0.get("notes", "critic halted")
            db.commit()
            return OrchestratorResult(ok=False, error=task.error)

        steps = plan.get("steps") or []
        episode: list[dict[str, Any]] = []

        for step in steps:
            step_id = step.get("id") or generate_id("step")
            self._publish_sync(Event(type="task.step.start", task_id=task_id, ts=self._ts(), payload={"step_id": step_id, "step": step}))

            exec_out = self.executor.execute_step(goal=goal, step=step, task_id=task_id)
            self._publish_sync(Event(type="task.step.exec", task_id=task_id, ts=self._ts(), payload={"step_id": step_id, **exec_out}))

            crit = self.critic.review_step(goal=goal, step=step, exec_out=exec_out)
            self._publish_sync(Event(type="task.step.critic", task_id=task_id, ts=self._ts(), payload={"step_id": step_id, **crit}))

            episode.append({"step": step, "exec": exec_out, "critic": crit})

            if crit.get("verdict") == "halt":
                task.status = "failed"
                task.error = crit.get("notes", "critic halted")
                db.commit()
                self._learn(db=db, task_id=task_id, goal=goal, episode=episode, ok=False)
                return OrchestratorResult(ok=False, error=task.error)

        result = {"success_criteria": plan.get("success_criteria"), "episode": episode}
        task.status = "succeeded"
        task.result = result
        db.commit()

        self._learn(db=db, task_id=task_id, goal=goal, episode=episode, ok=True)
        self._publish_sync(Event(type="task.done", task_id=task_id, ts=self._ts(), payload={"status": "succeeded"}))
        logger.info("Omniscient AI OS achieved autonomous execution 🧠⚡")
        return OrchestratorResult(ok=True, result=result)

    def _learn(self, *, db: Session, task_id: str, goal: str, episode: list[dict[str, Any]], ok: bool) -> None:
        learn = self.learner.extract_memories(goal=goal, episode=episode, ok=ok)
        self._publish_sync(Event(type="task.learn", task_id=task_id, ts=self._ts(), payload=learn))
        for m in learn.get("memories", []):
            kind = m.get("kind") or "episode"
            content = m.get("content") or ""
            if content.strip():
                add_memory(db, task_id=task_id, kind=kind, content=content, metadata={"ok": ok})

    def _publish_sync(self, event: Event) -> None:
        publish_event_sync(event)

