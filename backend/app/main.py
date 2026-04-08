from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from tenacity import retry, stop_after_attempt, wait_exponential_jitter

from app.api.routes import router as api_router
from app.api.websocket import router as ws_router
from app.core.config import settings
from app.core.db import Base, engine
from app.core.logger import configure_logging
from app.integrations.n8n import router as n8n_router

logger = logging.getLogger(__name__)


@retry(stop=stop_after_attempt(20), wait=wait_exponential_jitter(initial=0.5, max=5))
def _startup_checks() -> None:
    # Postgres
    Base.metadata.create_all(bind=engine)

    # Redis (required for celery broker/result and redis event streaming)
    if settings.task_execution_mode == "celery" or settings.events_backend == "redis":
        import redis

        r = redis.Redis.from_url(settings.redis_url, decode_responses=True)
        if r.ping() is not True:
            raise RuntimeError("Redis ping failed")

    # Chroma (server preferred; persistent fallback handled in VectorStore)
    try:
        import chromadb

        client = chromadb.HttpClient(host=settings.chroma_host, port=settings.chroma_port)
        hb = client.heartbeat()
        if not hb:
            raise RuntimeError("Chroma heartbeat failed")
    except Exception as e:
        logger.warning("Chroma HTTP not reachable; will use persistent fallback if needed (%s)", e)


def create_app() -> FastAPI:
    configure_logging(settings.log_level)

    app = FastAPI(title=settings.project_name)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router)
    app.include_router(ws_router)
    app.include_router(n8n_router)

    @app.on_event("startup")
    def _startup() -> None:
        _startup_checks()
        logger.info("startup ok (db/redis/chroma connected)")

    return app


app = create_app()

