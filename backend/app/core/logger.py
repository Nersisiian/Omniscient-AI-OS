from __future__ import annotations

import logging
import sys


def configure_logging(level: str = "INFO") -> None:
    # Windows consoles can default to non-UTF encodings (e.g., cp1251),
    # which breaks emoji/unicode logs. Prefer reconfigure (doesn't replace sys.stdout).
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )

