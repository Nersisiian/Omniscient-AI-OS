import asyncio
import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core.config import settings
from app.core.events import close_event_stream, get_event_stream

logger = logging.getLogger(__name__)

router = APIRouter()


@router.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await ws.accept()
    stream = await get_event_stream()
    try:
        while True:
            if settings.events_backend == "inmemory":
                try:
                    data = await asyncio.wait_for(stream.get(), timeout=0.2)
                    await ws.send_text(data)
                except asyncio.TimeoutError:
                    pass
            else:
                msg = await stream.get_message(ignore_subscribe_messages=True, timeout=1.0)
                if msg and msg.get("type") == "message":
                    data = msg.get("data")
                    if isinstance(data, str):
                        await ws.send_text(data)

            # allow client pings (non-blocking)
            try:
                await asyncio.wait_for(ws.receive_text(), timeout=0.01)
            except asyncio.TimeoutError:
                pass
            except Exception:
                pass
    except WebSocketDisconnect:
        await close_event_stream(stream)
    except Exception:
        await close_event_stream(stream)

