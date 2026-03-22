"""API integration tests — auth, webhook, ingest, chat SSE, health."""

from __future__ import annotations

import hashlib
import hmac
import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from api.config import settings


# ── Health Tests ──────────────────────────────────────────────────────────────

class TestHealth:
    def test_health_returns_200(self, client):
        with patch("api.routes.health.QdrantClient") as mock_qdrant:
            mock_qdrant.return_value.get_collections.return_value = MagicMock()
            resp = client.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert "status" in data
        assert "db" in data


# ── Auth Tests ────────────────────────────────────────────────────────────────

class TestAuth:
    def test_register_creates_user(self, client):
        resp = client.post("/auth/register", json={
            "email": "newuser@test.com",
            "password": "SecurePass123!"
        })
        assert resp.status_code == 201
        assert resp.json()["email"] == "newuser@test.com"

    def test_register_duplicate_email_returns_409(self, client):
        payload = {"email": "dup@test.com", "password": "SecurePass123!"}
        client.post("/auth/register", json=payload)
        resp = client.post("/auth/register", json=payload)
        assert resp.status_code == 409

    def test_login_returns_tokens(self, client):
        client.post("/auth/register", json={
            "email": "login@test.com",
            "password": "SecurePass123!"
        })
        resp = client.post("/auth/login", json={
            "email": "login@test.com",
            "password": "SecurePass123!"
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    def test_login_wrong_password_returns_401(self, client):
        client.post("/auth/register", json={"email": "w@test.com", "password": "RightPass1!"})
        resp = client.post("/auth/login", json={"email": "w@test.com", "password": "Wrong!"})
        assert resp.status_code == 401

    def test_protected_route_no_auth_returns_401(self, client):
        resp = client.get("/reviews")
        assert resp.status_code == 401


# ── Webhook Tests ─────────────────────────────────────────────────────────────

class TestWebhook:
    def _sign(self, body: bytes) -> str:
        sig = hmac.new(
            settings.github_webhook_secret.encode(), body, hashlib.sha256
        ).hexdigest()
        return f"sha256={sig}"

    def test_invalid_signature_returns_401(self, client):
        payload = json.dumps({"action": "opened"}).encode()
        resp = client.post(
            "/webhook/github",
            content=payload,
            headers={
                "X-Hub-Signature-256": "sha256=invalidsig",
                "X-GitHub-Event": "pull_request",
                "Content-Type": "application/json",
            },
        )
        assert resp.status_code == 401

    def test_non_pr_event_is_ignored(self, client):
        payload = json.dumps({"action": "created"}).encode()
        sig = self._sign(payload)
        resp = client.post(
            "/webhook/github",
            content=payload,
            headers={
                "X-Hub-Signature-256": sig,
                "X-GitHub-Event": "push",
                "Content-Type": "application/json",
            },
        )
        assert resp.status_code == 202
        assert resp.json()["status"] == "ignored"


# ── Ingest Tests ──────────────────────────────────────────────────────────────

class TestIngest:
    def test_ingest_without_auth_returns_401(self, client, tmp_path):
        pdf = tmp_path / "test.pdf"
        pdf.write_bytes(b"%PDF-1.4")
        with open(pdf, "rb") as f:
            resp = client.post(
                "/ingest",
                files={"file": ("test.pdf", f, "application/pdf")},
            )
        assert resp.status_code == 401

    def test_ingest_unsupported_type_returns_415(self, client, auth_token):
        resp = client.post(
            "/ingest",
            files={"file": ("test.txt", b"hello", "text/plain")},
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        assert resp.status_code == 415

    @patch("api.routes.rag.ingest_document_task")
    def test_ingest_pdf_accepted(self, mock_task, client, auth_token, tmp_path):
        mock_task.apply_async.return_value = MagicMock(id="task-123")

        pdf = tmp_path / "arch.pdf"
        pdf.write_bytes(b"%PDF-1.4 fake pdf content here")
        with open(pdf, "rb") as f:
            resp = client.post(
                "/ingest",
                files={"file": ("arch.pdf", f, "application/pdf")},
                headers={"Authorization": f"Bearer {auth_token}"},
            )
        assert resp.status_code == 202
        data = resp.json()
        assert data["doc_type"] == "pdf"
        assert "task_id" in data


# ── Chat SSE Tests ────────────────────────────────────────────────────────────

class TestChatSSE:
    @patch("api.routes.chat.build_chat_engine")
    def test_chat_sse_streams_events(self, mock_engine_builder, client, auth_token):
        async def fake_stream(*args, **kwargs):
            for token in ["Hello", " ", "World"]:
                yield token

        mock_engine = AsyncMock()
        mock_engine.astream_chat = fake_stream
        mock_engine_builder.return_value = mock_engine

        with client.stream(
            "GET",
            "/chat?query=What+is+our+architecture",
            headers={"Authorization": f"Bearer {auth_token}"},
        ) as resp:
            assert resp.status_code == 200
            assert "text/event-stream" in resp.headers.get("content-type", "")
