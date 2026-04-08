from __future__ import annotations

import json
from typing import Any

from app.brain.llm_client import LLMClient
from app.brain.prompts import CRITIC_SYSTEM


class CriticAgent:
    def __init__(self) -> None:
        self.llm = LLMClient()

    def review_plan(self, *, goal: str, plan: dict[str, Any]) -> dict[str, Any]:
        user = json.dumps({"goal": goal, "plan": plan}, ensure_ascii=False)
        return self.llm.json_chat(system=CRITIC_SYSTEM, user=user)

    def review_step(self, *, goal: str, step: dict[str, Any], exec_out: dict[str, Any]) -> dict[str, Any]:
        user = json.dumps({"goal": goal, "step": step, "execution": exec_out}, ensure_ascii=False)
        return self.llm.json_chat(system=CRITIC_SYSTEM, user=user)

