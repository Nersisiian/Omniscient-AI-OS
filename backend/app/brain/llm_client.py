from __future__ import annotations

import json
import logging
from typing import Any

from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential_jitter

from app.core.config import settings

logger = logging.getLogger(__name__)


class LLMClient:
    def __init__(self) -> None:
        self._client = OpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None

    def enabled(self) -> bool:
        return self._client is not None

    @retry(stop=stop_after_attempt(3), wait=wait_exponential_jitter(initial=1, max=8))
    def json_chat(self, system: str, user: str) -> dict[str, Any]:
        if settings.llm_mock or not self._client:
            return self._mock(system=system, user=user)

        resp = self._client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=0.2,
        )
        content = resp.choices[0].message.content or ""
        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            logger.warning("LLM returned non-JSON: %s", content[:500])
            raise RuntimeError("LLM returned non-JSON output") from e

    def _mock(self, *, system: str, user: str) -> dict[str, Any]:
        """
        Deterministic local simulation mode.
        Enables end-to-end runtime testing without external OpenAI dependency.
        """
        sys_lower = system.lower()
        try:
            payload = json.loads(user)
        except Exception:
            payload = {"raw": user}

        # Planner
        if "planner agent" in sys_lower:
            goal = payload.get("goal", "")
            return {
                "steps": [
                    {"id": "s1", "description": f"Open a relevant page for: {goal}", "tool_hint": "browser.goto"},
                    {"id": "s2", "description": "Observe the page and capture screenshot/title", "tool_hint": "browser.observe"},
                ],
                "success_criteria": "Page opened and observation captured.",
            }

        # Executor: choose tool call based on step hint
        if "executor agent" in sys_lower:
            step = (payload.get("step") or {}) if isinstance(payload, dict) else {}
            hint = (step.get("tool_hint") or "").strip()
            if hint == "browser.goto":
                return {"action": {"name": "browser.goto", "args": {"url": "https://example.com"}}, "observation": "navigated"}
            return {"action": {"name": "browser.observe", "args": {}}, "observation": "observed"}

        # Critic: approve unless something obviously failed
        if "critic agent" in sys_lower:
            return {"verdict": "approve", "notes": "Looks good."}

        # Learner: store one episode memory
        if "learner agent" in sys_lower:
            goal = payload.get("goal", "")
            ok = payload.get("ok", True)
            return {"memories": [{"kind": "episode", "content": f"Goal: {goal}\nOutcome: {'success' if ok else 'failure'}\nKey lesson: Use browser.goto then browser.observe."}]}

        return {"error": "mock_unhandled"}

