"""Async Celery task — orchestrates multimodal document ingestion into Qdrant."""

from __future__ import annotations

import time
import uuid

from celery import Task
from sqlalchemy import update

from workers.celery_app import celery_app


class DBTask(Task):
    def get_sync_session(self):
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker
        from api.config import settings

        engine = create_engine(settings.sync_database_url)
        return sessionmaker(bind=engine)()


@celery_app.task(
    bind=True,
    base=DBTask,
    name="workers.ingestion_worker.ingest_document_task",
    max_retries=3,
    default_retry_delay=30,
    time_limit=600,
    soft_time_limit=540,
)
def ingest_document_task(
    self,
    document_id: str,
    file_path: str,
    doc_type: str,
    user_id: str,
) -> dict:
    """
    Multimodal ingestion pipeline:
    - PDF: PyMuPDF extract → chunk → OpenAI embed → Qdrant upsert
    - Image: CLIP embed → Qdrant upsert
    - Audio: Whisper transcribe → chunk → OpenAI embed → Qdrant upsert
    """
    from api.config import settings
    from api.models.document import Document
    from rag_engine.vector_store import QdrantStore
    from rag_engine.embeddings import embed_texts
    from workers.mlflow_tracker import log_ingestion_metrics

    db = self.get_sync_session()
    start_time = time.time()

    db.execute(
        update(Document).where(Document.id == uuid.UUID(document_id)).values(status="processing")
    )
    db.commit()

    try:
        store = QdrantStore()
        collection = settings.qdrant_collection_docs
        qdrant_ids: list[str] = []

        if doc_type == "pdf":
            from rag_engine.ingestion.pdf_loader import load_pdf
            chunks = load_pdf(file_path)
            texts = [c.text for c in chunks]
            payloads = [
                {**c.metadata, "document_id": document_id, "user_id": user_id}
                for c in chunks
            ]
            vectors = embed_texts(texts)
            qdrant_ids = store.upsert_text_points(collection, texts, vectors, payloads)

        elif doc_type == "image":
            from rag_engine.ingestion.image_loader import load_image
            chunk = load_image(file_path, document_id, user_id)
            pid = store.upsert_image_point(collection, chunk.embedding, chunk.metadata)
            qdrant_ids = [pid]

        elif doc_type == "audio":
            from rag_engine.ingestion.audio_loader import transcribe_audio
            chunks = transcribe_audio(file_path, document_id, user_id)
            texts = [c.text for c in chunks]
            payloads = [c.metadata for c in chunks]
            vectors = embed_texts(texts)
            qdrant_ids = store.upsert_text_points(collection, texts, vectors, payloads)

        duration = time.time() - start_time
        log_ingestion_metrics(
            doc_type=doc_type,
            chunk_count=len(qdrant_ids),
            file_size_bytes=__import__("os").path.getsize(file_path),
            duration_seconds=duration,
        )

        db.execute(
            update(Document)
            .where(Document.id == uuid.UUID(document_id))
            .values(
                status="ready",
                qdrant_ids=qdrant_ids,
                chunk_count=len(qdrant_ids),
            )
        )
        db.commit()

        return {"document_id": document_id, "chunks": len(qdrant_ids), "doc_type": doc_type}

    except Exception as exc:
        db.execute(
            update(Document)
            .where(Document.id == uuid.UUID(document_id))
            .values(status="failed", error_message=str(exc))
        )
        db.commit()
        raise self.retry(exc=exc)
    finally:
        db.close()
