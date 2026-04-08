from __future__ import annotations

import base64
import io
from dataclasses import dataclass
from typing import Any

from app.core.config import settings


@dataclass
class DesktopObservation:
    screenshot_b64: str


class DesktopController:
    def _ensure_enabled(self) -> None:
        if not settings.enable_desktop_automation:
            raise RuntimeError("Desktop automation is disabled (ENABLE_DESKTOP_AUTOMATION=false).")

    def _pyautogui(self):
        self._ensure_enabled()
        try:
            import pyautogui  # type: ignore
        except Exception as e:
            raise RuntimeError("PyAutoGUI is not available in this environment (no GUI/display).") from e
        return pyautogui

    def click(self, x: int, y: int) -> DesktopObservation:
        pg = self._pyautogui()
        pg.click(x=x, y=y)
        return self.observe()

    def type(self, text: str) -> DesktopObservation:
        pg = self._pyautogui()
        pg.write(text, interval=0.01)
        return self.observe()

    def hotkey(self, *keys: str) -> DesktopObservation:
        pg = self._pyautogui()
        pg.hotkey(*keys)
        return self.observe()

    def observe(self) -> DesktopObservation:
        pg = self._pyautogui()
        img = pg.screenshot()
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
        return DesktopObservation(screenshot_b64=b64)


def available_desktop_tools() -> dict[str, Any]:
    return {
        "desktop.click": {"args": {"x": "int", "y": "int"}},
        "desktop.type": {"args": {"text": "string"}},
        "desktop.hotkey": {"args": {"keys": ["string"]}},
        "desktop.observe": {"args": {}},
    }

