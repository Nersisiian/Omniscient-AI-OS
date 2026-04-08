from __future__ import annotations

import json
from typing import Any

from app.automation.browser import BrowserController, available_browser_tools
from app.automation.desktop import DesktopController, available_desktop_tools
from app.brain.llm_client import LLMClient
from app.brain.prompts import EXECUTOR_SYSTEM
from app.core.config import settings
from app.vision.vision_engine import detect_ui_elements


class ExecutorAgent:
    """
    Executes steps through tool interfaces. The LLM selects a tool call. Tools are real:
    Playwright for browser, PyAutoGUI for desktop, and a vision engine to map UI regions.
    """

    def __init__(self) -> None:
        self.llm = LLMClient()

    def execute_step(self, *, goal: str, step: dict[str, Any], task_id: str) -> dict[str, Any]:
        tools = {}
        tools.update(available_browser_tools())
        if settings.enable_desktop_automation:
            tools.update(available_desktop_tools())
        tools["vision.detect_ui_elements"] = {"args": {"screenshot_b64": "string"}}

        # Start with browser as primary.
        browser = BrowserController()
        desktop = DesktopController()
        try:
            user = json.dumps({"goal": goal, "step": step, "tools": tools}, ensure_ascii=False)
            llm_out = self.llm.json_chat(system=EXECUTOR_SYSTEM, user=user)
            action = llm_out.get("action") or {}
            name = action.get("name")
            args = action.get("args") or {}

            observation: Any = None
            if name == "browser.goto":
                observation = browser.goto(args["url"])
            elif name == "browser.click":
                observation = browser.click(args["selector"])
            elif name == "browser.type":
                observation = browser.type(args["selector"], args["text"])
            elif name == "browser.observe":
                observation = browser.observe()
            elif name == "desktop.click":
                if not settings.enable_desktop_automation:
                    raise RuntimeError("Desktop automation is disabled.")
                observation = desktop.click(int(args["x"]), int(args["y"]))
            elif name == "desktop.type":
                if not settings.enable_desktop_automation:
                    raise RuntimeError("Desktop automation is disabled.")
                observation = desktop.type(args["text"])
            elif name == "desktop.hotkey":
                if not settings.enable_desktop_automation:
                    raise RuntimeError("Desktop automation is disabled.")
                keys = args.get("keys") or []
                observation = desktop.hotkey(*keys)
            elif name == "desktop.observe":
                if not settings.enable_desktop_automation:
                    raise RuntimeError("Desktop automation is disabled.")
                observation = desktop.observe()
            elif name == "vision.detect_ui_elements":
                elements = detect_ui_elements(args["screenshot_b64"])
                observation = {"elements": [e.__dict__ for e in elements]}
            else:
                raise RuntimeError(f"Unknown action: {name}")

            obs_payload = observation.__dict__ if hasattr(observation, "__dict__") else observation
            return {"action": action, "observation": llm_out.get("observation") or "ok", "artifacts": {"tool_observation": obs_payload}}
        finally:
            browser.close()

