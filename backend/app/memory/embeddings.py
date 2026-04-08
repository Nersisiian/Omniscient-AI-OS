from __future__ import annotations

import hashlib
from functools import lru_cache

from app.core.config import settings


@lru_cache(maxsize=1)
def get_embedding_model():
    if settings.embeddings_backend != "sentence_transformers":
        return None
    try:
        from sentence_transformers import SentenceTransformer  # type: ignore
    except Exception as e:
        raise RuntimeError(
            "sentence-transformers is not available; set EMBEDDINGS_BACKEND=hash for local simulation."
        ) from e
    return SentenceTransformer(settings.embedding_model)


def embed_texts(texts: list[str]) -> list[list[float]]:
    if settings.embeddings_backend == "hash":
        # Deterministic lightweight embedding (no ML deps), suitable for runtime simulation.
        # 384 dims to match common ST models.
        out: list[list[float]] = []
        for t in texts:
            h = hashlib.sha256(t.encode("utf-8")).digest()
            vec = []
            for i in range(384):
                b = h[i % len(h)]
                vec.append((b / 255.0) * 2.0 - 1.0)
            out.append(vec)
        return out

    model = get_embedding_model()
    vectors = model.encode(texts, normalize_embeddings=True)
    return [v.tolist() for v in vectors]

