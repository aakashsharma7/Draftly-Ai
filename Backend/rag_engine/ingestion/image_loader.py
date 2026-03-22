"""CLIP-based image loader — generate embeddings and prepare Qdrant payloads."""

from __future__ import annotations

from pathlib import Path
from typing import NamedTuple


class ImageChunk(NamedTuple):
    embedding: list[float]
    metadata: dict


def load_image(file_path: str, document_id: str, user_id: str) -> ImageChunk:
    """
    Generate a CLIP embedding for an image file.

    Args:
        file_path: Absolute path to the image (JPEG/PNG/WebP)
        document_id: DB document ID for metadata linkage
        user_id: User ID for payload scoping

    Returns:
        ImageChunk with CLIP embedding and Qdrant payload
    """
    from rag_engine.embeddings import embed_image

    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Image not found: {file_path}")

    embedding = embed_image(str(path))

    metadata = {
        "source": path.name,
        "doc_type": "image",
        "document_id": document_id,
        "user_id": user_id,
        "file_path": str(path),
        "suffix": path.suffix.lower(),
    }

    return ImageChunk(embedding=embedding, metadata=metadata)
