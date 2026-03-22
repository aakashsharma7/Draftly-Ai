"""Tests for the RAG Engine — PDF loader, audio transcription, hybrid retriever."""

from __future__ import annotations

import io
import os
import tempfile
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest


# ── PDF Loader Tests ──────────────────────────────────────────────────────────

class TestPDFLoader:
    def test_pdf_loader_raises_on_missing_file(self):
        from rag_engine.ingestion.pdf_loader import load_pdf

        with pytest.raises(FileNotFoundError):
            load_pdf("/nonexistent/file.pdf")

    def test_pdf_loader_chunks_text(self, tmp_path):
        """Create a minimal PDF with fitz and verify chunking."""
        try:
            import fitz
        except ImportError:
            pytest.skip("PyMuPDF not installed")

        from rag_engine.ingestion.pdf_loader import load_pdf

        pdf_path = tmp_path / "test.pdf"
        doc = fitz.open()
        page = doc.new_page()
        page.insert_text((50, 50), "Hello DevMind. " * 200)  # ~600 words
        doc.save(str(pdf_path))
        doc.close()

        chunks = load_pdf(str(pdf_path))
        assert len(chunks) >= 1
        assert all(isinstance(c.text, str) for c in chunks)
        assert all(c.metadata["doc_type"] == "pdf" for c in chunks)

    def test_chunk_metadata_has_required_fields(self, tmp_path):
        try:
            import fitz
        except ImportError:
            pytest.skip("PyMuPDF not installed")

        from rag_engine.ingestion.pdf_loader import load_pdf

        pdf_path = tmp_path / "test.pdf"
        doc = fitz.open()
        page = doc.new_page()
        page.insert_text((50, 50), "Architecture document content.")
        doc.save(str(pdf_path))
        doc.close()

        chunks = load_pdf(str(pdf_path))
        if chunks:
            meta = chunks[0].metadata
            assert "source" in meta
            assert "page" in meta
            assert "chunk_index" in meta


# ── Audio Loader Tests ────────────────────────────────────────────────────────

class TestAudioLoader:
    @patch("rag_engine.ingestion.audio_loader.whisper")
    def test_transcription_chunking(self, mock_whisper, tmp_path):
        """Mock Whisper and verify chunk splitting logic."""
        # Create a fake audio file
        audio_path = tmp_path / "meeting.mp3"
        audio_path.write_bytes(b"\x00" * 1024)

        mock_model = MagicMock()
        mock_model.transcribe.return_value = {
            "text": "Design discussion meeting. " * 100,
            "segments": [
                {"text": "Design discussion meeting.", "start": i * 5.0, "end": (i + 1) * 5.0}
                for i in range(100)
            ],
        }
        mock_whisper.load_model.return_value = mock_model

        from rag_engine.ingestion.audio_loader import transcribe_audio

        chunks = transcribe_audio(str(audio_path), "doc-123", "user-456")
        assert len(chunks) >= 1
        assert all(c.metadata["doc_type"] == "audio" for c in chunks)
        assert all(c.metadata["document_id"] == "doc-123" for c in chunks)

    def test_audio_loader_raises_on_missing_file(self):
        from rag_engine.ingestion.audio_loader import transcribe_audio

        with pytest.raises(FileNotFoundError):
            transcribe_audio("/nonexistent/audio.mp3", "doc-id", "user-id")


# ── Hybrid Retriever Tests ────────────────────────────────────────────────────

class TestHybridRetriever:
    @pytest.mark.asyncio
    @patch("rag_engine.retriever.QdrantStore")
    @patch("rag_engine.retriever.embed_query")
    async def test_hybrid_search_returns_chunks(self, mock_embed, mock_store_cls):
        from rag_engine.retriever import hybrid_search

        mock_embed.return_value = [0.1] * 1536

        mock_result = MagicMock()
        mock_result.id = "point-1"
        mock_result.score = 0.9
        mock_result.payload = {
            "text": "Architecture document text",
            "source": "architecture.pdf",
            "user_id": "user-123",
        }

        mock_client = MagicMock()
        mock_client.search.return_value = [mock_result]
        mock_store = MagicMock()
        mock_store.client = mock_client
        mock_store_cls.return_value = mock_store

        chunks = await hybrid_search("What is the system architecture?", limit=3)

        assert len(chunks) >= 1
        assert chunks[0].text == "Architecture document text"
        assert chunks[0].score > 0

    @pytest.mark.asyncio
    @patch("rag_engine.retriever.QdrantStore")
    @patch("rag_engine.retriever.embed_query")
    async def test_retrieve_for_review_formats_context(self, mock_embed, mock_store_cls):
        from rag_engine.retriever import retrieve_for_review

        mock_embed.return_value = [0.1] * 1536

        mock_result = MagicMock()
        mock_result.id = "p1"
        mock_result.score = 0.85
        mock_result.payload = {"text": "Backend uses FastAPI", "source": "arch.pdf", "user_id": "u1"}

        mock_client = MagicMock()
        mock_client.search.return_value = [mock_result]
        mock_store = MagicMock()
        mock_store.client = mock_client
        mock_store_cls.return_value = mock_store

        context = await retrieve_for_review("org/repo", "authentication service")
        assert "Retrieved Project Context" in context
        assert "FastAPI" in context

    @pytest.mark.asyncio
    @patch("rag_engine.retriever.QdrantStore")
    @patch("rag_engine.retriever.embed_query")
    async def test_hybrid_search_empty_collection(self, mock_embed, mock_store_cls):
        from rag_engine.retriever import hybrid_search

        mock_embed.return_value = [0.0] * 1536
        mock_client = MagicMock()
        mock_client.search.return_value = []
        mock_store = MagicMock()
        mock_store.client = mock_client
        mock_store_cls.return_value = mock_store

        chunks = await hybrid_search("no docs", limit=5)
        assert chunks == []
