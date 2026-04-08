from __future__ import annotations

import base64
from dataclasses import dataclass
from typing import Any

from playwright.sync_api import sync_playwright

from app.core.config import settings


@dataclass
class BrowserObservation:
    url: str
    title: str
    screenshot_b64: str


class BrowserController:
    def __init__(self) -> None:
        self._playwright = sync_playwright().start()
        self._browser = self._playwright.chromium.launch(headless=settings.playwright_headless)
        self._page = self._browser.new_page()

    def close(self) -> None:
        try:
            self._browser.close()
        finally:
            self._playwright.stop()

    def goto(self, url: str) -> BrowserObservation:
        self._page.goto(url, wait_until="domcontentloaded")
        return self.observe()

    def click(self, selector: str) -> BrowserObservation:
        self._page.click(selector, timeout=10_000)
        return self.observe()

    def type(self, selector: str, text: str) -> BrowserObservation:
        self._page.fill(selector, text)
        return self.observe()

    def observe(self) -> BrowserObservation:
        shot = self._page.screenshot(full_page=True)
        b64 = base64.b64encode(shot).decode("utf-8")
        return BrowserObservation(url=self._page.url, title=self._page.title(), screenshot_b64=b64)


def available_browser_tools() -> dict[str, Any]:
    return {
        "browser.goto": {"args": {"url": "string"}},
        "browser.click": {"args": {"selector": "string"}},
        "browser.type": {"args": {"selector": "string", "text": "string"}},
        "browser.observe": {"args": {}},
    }

