from __future__ import annotations

import json
from typing import Any

from app.brain.llm_client import LLMClient
from app.brain.prompts import LEARNER_SYSTEM


class LearnerAgent:
    def __init__(self) -> None:
        self.llm = LLMClient()

    def extract_memories(self, *, goal: str, episode: list[dict[str, Any]], ok: bool) -> dict[str, Any]:
        user = json.dumps({"goal": goal, "ok": ok, "episode": episode}, ensure_ascii=False)
        return self.llm.json_chat(system=LEARNER_SYSTEM, user=user)

