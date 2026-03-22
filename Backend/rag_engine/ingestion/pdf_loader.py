"""PDF text extraction and chunking using PyMuPDF + LlamaIndex."""

from __future__ import annotations

from pathlib import Path
from typing import NamedTuple

import fitz  # PyMuPDF


class TextChunk(NamedTuple):
    text: str
    page: int
    chunk_index: int
    metadata: dict


def load_pdf(file_path: str, chunk_size: int = 800, chunk_overlap: int = 100) -> list[TextChunk]:
    """
    Extract text from a PDF file and split into overlapping chunks.

    Args:
        file_path: Absolute path to the PDF file
        chunk_size: Target characters per chunk
        chunk_overlap: Overlap between consecutive chunks

    Returns:
        List of TextChunk namedtuples ready for embedding
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {file_path}")

    doc = fitz.open(str(path))
    chunks: list[TextChunk] = []
    chunk_index = 0

    for page_num, page in enumerate(doc, start=1):
        page_text = page.get_text("text").strip()
        if not page_text:
            continue

        # Split into overlapping chunks
        start = 0
        while start < len(page_text):
            end = start + chunk_size
            chunk_text = page_text[start:end].strip()
            if chunk_text:
                chunks.append(TextChunk(
                    text=chunk_text,
                    page=page_num,
                    chunk_index=chunk_index,
                    metadata={
                        "source": path.name,
                        "page": page_num,
                        "chunk_index": chunk_index,
                        "doc_type": "pdf",
                    },
                ))
                chunk_index += 1
            start += chunk_size - chunk_overlap

    doc.close()
    return chunks


def extract_metadata(file_path: str) -> dict:
    """Extract PDF metadata (title, author, creation date)."""
    doc = fitz.open(file_path)
    meta = doc.metadata or {}
    doc.close()
    return {
        "title": meta.get("title", ""),
        "author": meta.get("author", ""),
        "creation_date": meta.get("creationDate", ""),
        "page_count": len(fitz.open(file_path)),
    }
