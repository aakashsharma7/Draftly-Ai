"""Qdrant vector store client — collection management, upsert, delete, search."""

from __future__ import annotations

from typing import Any
from uuid import uuid4

from qdrant_client import QdrantClient
from qdrant_client.http import models as qdrant_models
from qdrant_client.http.models import (
    Distance,
    PointStruct,
    SparseVector,
    VectorParams,
)

from api.config import settings

# Embedding dimensions
TEXT_DIM = 1536      # text-embedding-3-small
CLIP_DIM = 512       # ViT-B/32 output


class QdrantStore:
    def __init__(self) -> None:
        self.client = QdrantClient(
            host=settings.qdrant_host,
            port=settings.qdrant_port,
            timeout=30,
        )

    def ensure_collections(self) -> None:
        """Create collections if they don't exist."""
        existing = {c.name for c in self.client.get_collections().collections}

        if settings.qdrant_collection_docs not in existing:
            self.client.create_collection(
                collection_name=settings.qdrant_collection_docs,
                vectors_config={
                    "text": VectorParams(size=TEXT_DIM, distance=Distance.COSINE),
                    "clip": VectorParams(size=CLIP_DIM, distance=Distance.COSINE),
                },
                sparse_vectors_config={
                    "bm25": qdrant_models.SparseVectorParams(
                        index=qdrant_models.SparseIndexParams(on_disk=False)
                    )
                },
                optimizers_config=qdrant_models.OptimizersConfigDiff(
                    indexing_threshold=20000,
                ),
            )

        if settings.qdrant_collection_code not in existing:
            self.client.create_collection(
                collection_name=settings.qdrant_collection_code,
                vectors_config={
                    "text": VectorParams(size=TEXT_DIM, distance=Distance.COSINE),
                },
                sparse_vectors_config={
                    "bm25": qdrant_models.SparseVectorParams(
                        index=qdrant_models.SparseIndexParams(on_disk=False)
                    )
                },
            )

    def upsert_text_points(
        self,
        collection: str,
        texts: list[str],
        vectors: list[list[float]],
        payloads: list[dict[str, Any]],
        ids: list[str] | None = None,
    ) -> list[str]:
        """Upsert text embeddings into the collection."""
        point_ids = ids or [str(uuid4()) for _ in texts]
        points = [
            PointStruct(
                id=pid,
                vector={"text": vec},
                payload={**payload, "text": text},
            )
            for pid, text, vec, payload in zip(point_ids, texts, vectors, payloads)
        ]
        self.client.upsert(collection_name=collection, points=points)
        return point_ids

    def upsert_image_point(
        self,
        collection: str,
        clip_vector: list[float],
        payload: dict[str, Any],
        point_id: str | None = None,
    ) -> str:
        """Upsert a CLIP image embedding."""
        pid = point_id or str(uuid4())
        self.client.upsert(
            collection_name=collection,
            points=[PointStruct(id=pid, vector={"clip": clip_vector}, payload=payload)],
        )
        return pid

    def delete_points(self, collection: str, point_ids: list[str]) -> None:
        """Delete specific points from a collection."""
        self.client.delete(
            collection_name=collection,
            points_selector=qdrant_models.PointIdsList(points=point_ids),
        )

    def search_text(
        self,
        collection: str,
        query_vector: list[float],
        limit: int = 8,
        payload_filter: dict | None = None,
    ) -> list[dict[str, Any]]:
        """Dense vector search."""
        filter_ = None
        if payload_filter:
            conditions = [
                qdrant_models.FieldCondition(
                    key=k, match=qdrant_models.MatchValue(value=v)
                )
                for k, v in payload_filter.items()
            ]
            filter_ = qdrant_models.Filter(must=conditions)

        results = self.client.search(
            collection_name=collection,
            query_vector=qdrant_models.NamedVector(name="text", vector=query_vector),
            limit=limit,
            query_filter=filter_,
            with_payload=True,
        )
        return [{"id": r.id, "score": r.score, "payload": r.payload} for r in results]
