from __future__ import annotations

import json

from app.brain.llm_client import LLMClient
from app.brain.prompts import PLANNER_SYSTEM


class PlannerAgent:
    def __init__(self) -> None:
        self.llm = LLMClient()

    def make_plan(self, *, goal: str, memories: list[dict]) -> dict:
        user = json.dumps({"goal": goal, "memories": memories}, ensure_ascii=False)
        return self.llm.json_chat(system=PLANNER_SYSTEM, user=user)

