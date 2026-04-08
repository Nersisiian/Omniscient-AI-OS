from __future__ import annotations

import logging
from typing import Any

import chromadb
from chromadb.config import Settings as ChromaSettings

from app.core.config import settings

logger = logging.getLogger(__name__)


class VectorStore:
    def __init__(self) -> None:
        self._client = self._make_client()
        self._collection = self._client.get_or_create_collection(name=settings.chroma_collection, metadata={"hnsw:space": "cosine"})

    def _make_client(self):
        """
        In Docker/production we use Chroma HttpClient (server mode).
        For local simulation, we fall back to PersistentClient if server is unavailable.
        """
        try:
            client = chromadb.HttpClient(
                host=settings.chroma_host,
                port=settings.chroma_port,
                settings=ChromaSettings(anonymized_telemetry=False),
            )
            client.heartbeat()
            return client
        except Exception:
            logger.warning("Chroma HTTP unavailable; falling back to PersistentClient at %s", settings.chroma_persist_path)
            return chromadb.PersistentClient(path=settings.chroma_persist_path, settings=ChromaSettings(anonymized_telemetry=False))

    def upsert(self, *, ids: list[str], embeddings: list[list[float]], documents: list[str], metadatas: list[dict[str, Any]]) -> None:
        self._collection.upsert(ids=ids, embeddings=embeddings, documents=documents, metadatas=metadatas)

    def query(self, *, embedding: list[float], n_results: int = 5, where: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        res = self._collection.query(query_embeddings=[embedding], n_results=n_results, where=where)
        out: list[dict[str, Any]] = []
        for i in range(len(res.get("ids", [[]])[0])):
            out.append(
                {
                    "id": res["ids"][0][i],
                    "document": res.get("documents", [[]])[0][i] if res.get("documents") else None,
                    "metadata": res.get("metadatas", [[]])[0][i] if res.get("metadatas") else None,
                    "distance": res.get("distances", [[]])[0][i] if res.get("distances") else None,
                }
            )
        return out


_store: VectorStore | None = None


def get_vector_store() -> VectorStore:
    global _store
    if _store is None:
        _store = VectorStore()
    return _store

