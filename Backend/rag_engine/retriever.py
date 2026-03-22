"""Hybrid retriever — semantic dense search + BM25 sparse search with RRF fusion."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from qdrant_client.http import models as qm

from api.config import settings
from rag_engine.embeddings import embed_query
from rag_engine.vector_store import QdrantStore

# BM25 hyperparameters
BM25_K1 = 1.5
BM25_B = 0.75


@dataclass
class RetrievedChunk:
    text: str
    score: float
    metadata: dict[str, Any]
    source: str


def _reciprocal_rank_fusion(
    dense_results: list[dict],
    sparse_results: list[dict],
    k: int = 60,
) -> list[dict]:
    """Combine dense + sparse rankings using Reciprocal Rank Fusion (RRF)."""
    scores: dict[str, float] = {}
    payloads: dict[str, dict] = {}

    for rank, r in enumerate(dense_results):
        pid = str(r["id"])
        scores[pid] = scores.get(pid, 0.0) + 1.0 / (k + rank + 1)
        payloads[pid] = r["payload"]

    for rank, r in enumerate(sparse_results):
        pid = str(r["id"])
        scores[pid] = scores.get(pid, 0.0) + 1.0 / (k + rank + 1)
        if pid not in payloads:
            payloads[pid] = r["payload"]

    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return [{"id": pid, "score": sc, "payload": payloads[pid]} for pid, sc in ranked]


def _tokenize(text: str) -> list[str]:
    """Simple tokenizer — lowercases and splits on whitespace/punctuation."""
    import re
    return re.findall(r"\b\w+\b", text.lower())


def _build_bm25_tokens(query: str, corpus_tokens: list[list[str]] | None = None) -> dict[int, float]:
    """
    Build a BM25-weighted sparse vector from query tokens.

    Uses rank_bm25 for proper TF-IDF weighting if corpus is provided,
    otherwise falls back to normalized TF with BM25-inspired weighting.

    Token IDs are derived from positive hash values for consistency.
    """
    import hashlib
    from math import log

    query_tokens = _tokenize(query)

    if corpus_tokens:
        # Use rank_bm25 for proper scoring
        try:
            from rank_bm25 import BM25Okapi
            bm25 = BM25Okapi(corpus_tokens, k1=BM25_K1, b=BM25_B)
            scores = bm25.get_scores(query_tokens)

            # Build sparse vector with token hash as ID
            result: dict[int, float] = {}
            for i, token in enumerate(query_tokens):
                h = int(hashlib.md5(token.encode()).hexdigest(), 16) % 100_000
                if scores[i] > 0:
                    result[h] = result.get(h, 0.0) + scores[i]

            # Normalize
            if result:
                max_score = max(result.values())
                result = {k: v / max_score for k, v in result.items()}

            return result
        except ImportError:
            pass  # Fall through to simple TF weighting

    # Simple TF weighting with BM25-inspired normalization
    tf: dict[int, float] = {}
    for token in query_tokens:
        h = int(hashlib.md5(token.encode()).hexdigest(), 16) % 100_000
        tf[h] = tf.get(h, 0.0) + 1.0

    # BM25-style normalization
    if tf:
        avg_tf = sum(tf.values()) / len(tf)
        for h in tf:
            tf[h] = (tf[h] * (BM25_K1 + 1)) / (tf[h] + BM25_K1)
        max_tf = max(tf.values())
        tf = {k: v / max_tf for k, v in tf.items()}

    return tf


async def hybrid_search(
    query: str,
    collection: str | None = None,
    user_id: str | None = None,
    limit: int = 8,
) -> list[RetrievedChunk]:
    """
    Run hybrid semantic + BM25 search and return fused, ranked results.

    Args:
        query: Natural language query string
        collection: Qdrant collection name (defaults to docs collection)
        user_id: Optional user filter for multi-tenant scoping
        limit: Number of final results to return
    """
    collection = collection or settings.qdrant_collection_docs
    store = QdrantStore()
    client = store.client

    # ── Dense (semantic) retrieval ────────────────────────────────────────
    query_vector = embed_query(query)
    payload_filter = None
    if user_id:
        payload_filter = qm.Filter(
            must=[qm.FieldCondition(key="user_id", match=qm.MatchValue(value=user_id))]
        )

    dense = client.search(
        collection_name=collection,
        query_vector=qm.NamedVector(name="text", vector=query_vector),
        limit=limit * 2,
        query_filter=payload_filter,
        with_payload=True,
    )
    dense_results = [{"id": r.id, "score": r.score, "payload": r.payload} for r in dense]

    # ── Sparse (BM25) retrieval ───────────────────────────────────────────
    bm25_tokens = _build_bm25_tokens(query)
    sparse_vector = qm.SparseVector(
        indices=list(bm25_tokens.keys()),
        values=list(bm25_tokens.values()),
    )
    try:
        sparse = client.search(
            collection_name=collection,
            query_vector=qm.NamedSparseVector(name="bm25", vector=sparse_vector),
            limit=limit * 2,
            query_filter=payload_filter,
            with_payload=True,
        )
        sparse_results = [{"id": r.id, "score": r.score, "payload": r.payload} for r in sparse]
    except Exception:
        sparse_results = []  # BM25 index optional — graceful fallback

    # ── RRF Fusion ────────────────────────────────────────────────────────
    fused = _reciprocal_rank_fusion(dense_results, sparse_results)[:limit]

    return [
        RetrievedChunk(
            text=r["payload"].get("text", ""),
            score=r["score"],
            metadata=r["payload"],
            source=r["payload"].get("source", "unknown"),
        )
        for r in fused
    ]


async def retrieve_for_review(repo_name: str, query: str, limit: int = 5) -> str:
    """
    Retrieve relevant project docs for a code review. Returns a formatted context string.
    """
    chunks = await hybrid_search(query=f"{repo_name} {query}", limit=limit)
    if not chunks:
        return "No relevant project documentation found."

    lines = ["## Retrieved Project Context"]
    for i, chunk in enumerate(chunks, 1):
        lines.append(f"\n### Source {i}: {chunk.source} (score: {chunk.score:.3f})")
        lines.append(chunk.text[:600])

    return "\n".join(lines)
