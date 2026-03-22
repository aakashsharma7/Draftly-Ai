"""RAG ingestion and document management endpoints."""

import os
import uuid
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, Query, UploadFile, status
from pydantic import BaseModel
from sqlalchemy import select

from api.config import settings
from api.dependencies import CurrentUser, DBSession
from api.models.document import Document

router = APIRouter(prefix="/ingest", tags=["rag"])

ALLOWED_TYPES = {
    "application/pdf": "pdf",
    "image/jpeg": "image",
    "image/png": "image",
    "image/webp": "image",
    "audio/mpeg": "audio",
    "audio/mp4": "audio",
    "audio/wav": "audio",
    "audio/x-wav": "audio",
    "audio/ogg": "audio",
}


class IngestResponse(BaseModel):
    document_id: uuid.UUID
    task_id: str
    filename: str
    doc_type: str
    status: str


class DocumentSummary(BaseModel):
    id: uuid.UUID
    original_filename: str
    doc_type: str
    status: str
    chunk_count: int
    file_size_bytes: int

    class Config:
        from_attributes = True


@router.post("", response_model=IngestResponse, status_code=status.HTTP_202_ACCEPTED)
async def ingest_document(
    current_user: CurrentUser,
    db: DBSession,
    file: UploadFile = File(...),
) -> IngestResponse:
    """Upload a PDF, image, or audio file for RAG ingestion."""
    content_type = file.content_type or ""
    doc_type = ALLOWED_TYPES.get(content_type)
    if not doc_type:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported file type: {content_type}. Allowed: PDF, JPG/PNG/WebP, MP3/WAV/OGG",
        )

    # Read and size check
    file_bytes = await file.read()
    if len(file_bytes) > settings.max_upload_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds {settings.max_upload_size_mb}MB limit",
        )

    # Save to disk
    safe_name = f"{uuid.uuid4()}_{Path(file.filename or 'upload').name}"
    dest_path = settings.upload_dir / safe_name
    dest_path.write_bytes(file_bytes)

    # DB record
    doc = Document(
        user_id=current_user.id,
        filename=str(dest_path),
        original_filename=file.filename or safe_name,
        doc_type=doc_type,
        qdrant_collection=settings.qdrant_collection_docs,
        file_size_bytes=len(file_bytes),
        status="pending",
    )
    db.add(doc)
    await db.flush()

    # Dispatch Celery worker
    from workers.ingestion_worker import ingest_document_task  # avoid circular

    task = ingest_document_task.apply_async(
        kwargs={
            "document_id": str(doc.id),
            "file_path": str(dest_path),
            "doc_type": doc_type,
            "user_id": str(current_user.id),
        },
        queue="ingestion",
    )
    doc.celery_task_id = task.id
    db.add(doc)

    return IngestResponse(
        document_id=doc.id,
        task_id=task.id,
        filename=file.filename or safe_name,
        doc_type=doc_type,
        status="queued",
    )


@router.get("/documents", response_model=list[DocumentSummary], tags=["rag"])
async def list_documents(
    current_user: CurrentUser,
    db: DBSession,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    doc_type: str | None = Query(None, pattern="^(pdf|image|audio)$"),
) -> list[Document]:
    query = select(Document).where(Document.user_id == current_user.id)
    if doc_type:
        query = query.where(Document.doc_type == doc_type)
    result = await db.execute(query.order_by(Document.created_at.desc()).limit(limit).offset(offset))
    return result.scalars().all()


@router.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["rag"])
async def delete_document(
    document_id: uuid.UUID,
    current_user: CurrentUser,
    db: DBSession,
) -> None:
    result = await db.execute(
        select(Document).where(Document.id == document_id, Document.user_id == current_user.id)
    )
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    # Remove from Qdrant
    try:
        from rag_engine.vector_store import QdrantStore
        store = QdrantStore()
        if doc.qdrant_ids:
            store.delete_points(doc.qdrant_collection, doc.qdrant_ids)
    except Exception:
        pass  # best-effort Qdrant cleanup

    # Remove file from disk
    try:
        Path(doc.filename).unlink(missing_ok=True)
    except Exception:
        pass

    await db.delete(doc)
