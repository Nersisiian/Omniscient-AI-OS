from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from typing import Any

import redis
import redis.asyncio as aioredis

from app.core.config import settings

EVENTS_CHANNEL = "omniscient:events"


@dataclass(frozen=True)
class Event:
    type: str
    task_id: str | None
    ts: str
    payload: dict[str, Any]


_inmemory_subscribers: set["asyncio.Queue[str]"] | None = None


def _get_inmemory_subscribers() -> set["asyncio.Queue[str]"]:
    global _inmemory_subscribers
    if _inmemory_subscribers is None:
        _inmemory_subscribers = set()
    return _inmemory_subscribers


def publish_event_sync(event: Event) -> None:
    """
    Cross-process event fanout for Celery + API using Redis Pub/Sub.
    This is required because the worker and backend run in different containers.
    """
    payload = json.dumps(asdict(event), ensure_ascii=False)
    if settings.events_backend == "inmemory":
        import asyncio

        subs = list(_get_inmemory_subscribers())
        for q in subs:
            try:
                q.put_nowait(payload)
            except asyncio.QueueFull:
                pass
        return

    r = redis.Redis.from_url(settings.redis_url, decode_responses=True)
    r.publish(EVENTS_CHANNEL, payload)


async def get_event_stream():
    """
    For redis: returns a PubSub object.
    For inmemory: returns an asyncio.Queue[str] subscribed to events.
    """
    if settings.events_backend == "inmemory":
        import asyncio

        q: asyncio.Queue[str] = asyncio.Queue(maxsize=1000)
        _get_inmemory_subscribers().add(q)
        return q

    r = aioredis.Redis.from_url(settings.redis_url, decode_responses=True)
    pubsub = r.pubsub()
    await pubsub.subscribe(EVENTS_CHANNEL)
    return pubsub


async def close_event_stream(stream) -> None:
    if settings.events_backend == "inmemory":
        _get_inmemory_subscribers().discard(stream)
        return
    try:
        await stream.unsubscribe()
        await stream.close()
    except Exception:
        pass

