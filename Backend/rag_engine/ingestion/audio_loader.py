"""Whisper audio transcription loader — transcribe and chunk into TextChunks."""

from __future__ import annotations

from pathlib import Path
from typing import NamedTuple

from api.config import settings

# Global Whisper model cache — loaded once per process
_whisper_model = None


def _get_whisper_model():
    """Get or load the cached Whisper model."""
    global _whisper_model
    if _whisper_model is None:
        import whisper
        _whisper_model = whisper.load_model(settings.whisper_model)
    return _whisper_model


class TextChunk(NamedTuple):
    text: str
    chunk_index: int
    metadata: dict


def transcribe_audio(file_path: str, document_id: str, user_id: str) -> list[TextChunk]:
    """
    Transcribe an audio file using OpenAI Whisper and split into text chunks.

    Args:
        file_path: Absolute path to audio file (MP3/WAV/OGG/M4A)
        document_id: DB document ID for metadata linkage
        user_id: User ID for Qdrant payload scoping

    Returns:
        List of TextChunk namedtuples ready for embedding
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Audio file not found: {file_path}")

    model = _get_whisper_model()

    # Transcribe — returns {"text": str, "segments": [...]}
    result = model.transcribe(str(path), verbose=False)
    full_text: str = result["text"].strip()
    segments = result.get("segments", [])

    chunks: list[TextChunk] = []

    if segments:
        # Use Whisper's own segment boundaries (natural speech pauses)
        # Group segments into ~500-word chunks
        buffer: list[str] = []
        word_count = 0
        chunk_index = 0

        for seg in segments:
            seg_text = seg["text"].strip()
            buffer.append(seg_text)
            word_count += len(seg_text.split())

            if word_count >= 400:
                combined = " ".join(buffer)
                chunks.append(TextChunk(
                    text=combined,
                    chunk_index=chunk_index,
                    metadata={
                        "source": path.name,
                        "doc_type": "audio",
                        "document_id": document_id,
                        "user_id": user_id,
                        "chunk_index": chunk_index,
                        "start_time": segments[max(0, chunk_index * 3)].get("start", 0),
                    },
                ))
                buffer = []
                word_count = 0
                chunk_index += 1

        if buffer:
            chunks.append(TextChunk(
                text=" ".join(buffer),
                chunk_index=chunk_index,
                metadata={
                    "source": path.name,
                    "doc_type": "audio",
                    "document_id": document_id,
                    "user_id": user_id,
                    "chunk_index": chunk_index,
                    "start_time": 0,
                },
            ))
    else:
        # Fallback: chunk by character count
        chunk_size = 1500
        for i, start in enumerate(range(0, len(full_text), chunk_size)):
            chunk_text = full_text[start:start + chunk_size].strip()
            if chunk_text:
                chunks.append(TextChunk(
                    text=chunk_text,
                    chunk_index=i,
                    metadata={
                        "source": path.name,
                        "doc_type": "audio",
                        "document_id": document_id,
                        "user_id": user_id,
                        "chunk_index": i,
                    },
                ))

    return chunks
