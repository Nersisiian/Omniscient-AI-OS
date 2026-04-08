from __future__ import annotations

import datetime as dt
from typing import Any

from sqlalchemy.orm import Session

from app.core.security import generate_id
from app.memory.embeddings import embed_texts
from app.memory.vector_store import get_vector_store
from app.models.memory import MemoryRecord


def add_memory(db: Session, *, task_id: str | None, kind: str, content: str, metadata: dict[str, Any] | None = None) -> str:
    mem_id = generate_id("mem")
    rec = MemoryRecord(id=mem_id, task_id=task_id, kind=kind, content=content)
    db.add(rec)
    db.commit()

    # Index into vector store for RAG
    embedding = embed_texts([content])[0]
    store = get_vector_store()
    store.upsert(
        ids=[mem_id],
        embeddings=[embedding],
        documents=[content],
        metadatas=[{"task_id": task_id, "kind": kind, "ts": dt.datetime.now(dt.timezone.utc).isoformat(), **(metadata or {})}],
    )
    return mem_id


def retrieve_similar(*, query: str, n_results: int = 5, where: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    embedding = embed_texts([query])[0]
    store = get_vector_store()
    return store.query(embedding=embedding, n_results=max(1, n_results), where=where)

