import math
import re

from app.config import KNOWLEDGE_DIR, settings

_chunks: list[dict] | None = None
_embeddings: list[list[float]] | None = None


def _load_chunks() -> list[dict]:
    global _chunks
    if _chunks is not None:
        return _chunks

    _chunks = []
    if not KNOWLEDGE_DIR.exists():
        return _chunks

    for path in sorted(KNOWLEDGE_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        parts = re.split(r"\n## ", text)
        for i, part in enumerate(parts):
            body = part if i == 0 else "## " + part
            _chunks.append(
                {
                    "source": path.name,
                    "title": path.stem.replace("-", " ").title(),
                    "content": body.strip()[:1200],
                }
            )
    return _chunks


def _cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    return dot / (na * nb + 1e-9)


def _embed_texts(texts: list[str]) -> list[list[float]]:
    from app.services.llm import get_client

    client = get_client()
    res = client.embeddings.create(model=settings.openai_embedding_model, input=texts)
    return [d.embedding for d in res.data]


def _ensure_embeddings() -> None:
    global _embeddings
    if _embeddings is not None or not settings.llm_available:
        return
    chunks = _load_chunks()
    if not chunks:
        return
    texts = [f"{c['title']}\n{c['content']}" for c in chunks]
    _embeddings = _embed_texts(texts)


def search_knowledge(query: str, k: int = 4) -> list[dict[str, str]]:
    chunks = _load_chunks()
    if not chunks:
        return []

    if settings.llm_available:
        try:
            _ensure_embeddings()
            if _embeddings:
                q_emb = _embed_texts([query])[0]
                scored = sorted(
                    zip(chunks, _embeddings),
                    key=lambda pair: _cosine(q_emb, pair[1]),
                    reverse=True,
                )
                return [c for c, _ in scored[:k]]
        except Exception:
            pass

    return _fallback_search(query, chunks, k)


def _fallback_search(query: str, chunks: list[dict], k: int) -> list[dict[str, str]]:
    words = [w for w in re.findall(r"[a-z]{4,}", query.lower())]
    scored: list[tuple[float, dict]] = []
    for chunk in chunks:
        text_lower = (chunk["title"] + " " + chunk["content"] + " " + chunk["source"]).lower()
        score = sum(2.0 if w in chunk["source"].lower() else 1.0 for w in words if w in text_lower)
        if score > 0:
            scored.append((score, chunk))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [c for _, c in scored[:k]] if scored else chunks[:k]
