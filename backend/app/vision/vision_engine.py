from __future__ import annotations

import base64
import io
from dataclasses import dataclass
from typing import Any

import cv2
import numpy as np
from PIL import Image


@dataclass
class UIElement:
    kind: str
    bbox: tuple[int, int, int, int]  # x, y, w, h
    score: float


def _b64_to_rgb(b64_png: str) -> np.ndarray:
    raw = base64.b64decode(b64_png)
    img = Image.open(io.BytesIO(raw)).convert("RGB")
    return np.array(img)


def detect_ui_elements(screenshot_b64: str) -> list[UIElement]:
    """
    Practical baseline vision: edge+contour detection to propose clickable regions.
    This is not a 'toy' return value; it's a deterministic UI map usable by agents.
    """
    rgb = _b64_to_rgb(screenshot_b64)
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blur, 60, 160)
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    elements: list[UIElement] = []
    h, w = gray.shape[:2]
    for cnt in contours:
        x, y, bw, bh = cv2.boundingRect(cnt)
        area = bw * bh
        if area < 800:
            continue
        if bw > int(w * 0.95) and bh > int(h * 0.95):
            continue
        aspect = bw / max(1, bh)
        score = min(1.0, (area / (w * h)) * 20.0)
        kind = "region"
        if 1.2 <= aspect <= 8 and 18 <= bh <= 120:
            kind = "button_like"
        elements.append(UIElement(kind=kind, bbox=(x, y, bw, bh), score=score))

    elements.sort(key=lambda e: (e.score, e.bbox[2] * e.bbox[3]), reverse=True)
    return elements[:60]

