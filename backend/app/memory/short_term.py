from __future__ import annotations

import json
from typing import Any

import redis

from app.core.config import settings


def _client() -> redis.Redis:
    return redis.Redis.from_url(settings.redis_url, decode_responses=True)


def set_context(task_id: str, context: dict[str, Any], ttl_seconds: int = 3600) -> None:
    r = _client()
    r.setex(f"ctx:{task_id}", ttl_seconds, json.dumps(context, ensure_ascii=False))


def get_context(task_id: str) -> dict[str, Any] | None:
    r = _client()
    val = r.get(f"ctx:{task_id}")
    return json.loads(val) if val else None

