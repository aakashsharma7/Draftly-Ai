# Draftly AI 🧠

> **Production-grade unified AI developer platform** combining a **Code Review Pipeline** and a **Multimodal RAG Engine** into a single, deeply integrated system.

[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?logo=fastapi)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)](https://python.org)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker)](https://docker.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                        Draftly AI                           │
│                                                             │
│  ┌──────────────────────┐  ┌──────────────────────────────┐ │
│  │  Code Review Engine  │  │    Multimodal RAG Engine     │ │
│  │                      │  │                              │ │
│  │  GitHub Webhook ──►  │  │  PDF / Image / Audio        │ │
│  │  Diff Parser         │  │       │                      │ │
│  │  AST (tree-sitter)   │  │  PyMuPDF / CLIP / Whisper   │ │
│  │  Bandit Security     │◄─┤       │                      │ │
│  │  LangChain + GPT-4o  │  │  Qdrant (Hybrid BM25+Dense) │ │
│  │  GitHub PR Comments  │  │       │                      │ │
│  └──────────────────────┘  │  LlamaIndex Chat Engine     │ │
│                             │  SSE /chat Streaming        │ │
│                             └──────────────────────────────┘ │
│                                                             │
│  FastAPI · Celery/Redis · PostgreSQL · MLflow · Docker      │
└─────────────────────────────────────────────────────────────┘
```

---

## 🚀 Features

### Code Review Pipeline
- 🔗 **GitHub Webhook** receiver with HMAC-SHA256 signature validation
- 🌲 **tree-sitter AST** parsing (Python, JavaScript/TypeScript)
- 🔒 **Bandit security scanning** with structured JSON output
- 🤖 **LangChain + GPT-4o** (Groq fallback) for intelligent inline comments
- 📝 Posts reviews directly to GitHub PRs via REST API
- 📚 **RAG-grounded** — cross-references your architecture docs during review

### Multimodal RAG Engine
- 📄 **PDF ingestion** (PyMuPDF overlapping chunks)
- 🖼️ **Image ingestion** (OpenAI CLIP `ViT-B/32` embeddings)
- 🎙️ **Audio ingestion** (OpenAI Whisper segment-aware transcription)
- 🔍 **Hybrid search** — dense (cosine) + sparse (BM25) with RRF fusion
- 💬 **SSE streaming chat** via LlamaIndex `CondensePlusContextChatEngine`
- 🧠 Multi-turn conversation memory per session

### Platform
- 🔑 **Dual auth**: JWT Bearer + `X-API-Key` header
- 🚦 **Rate limiting** via slowapi (configurable per-minute)
- ⚡ **Celery + Redis** async job queues (`reviews` + `ingestion` queues)
- 📊 **MLflow** experiment tracking for all reviews and RAG queries
- 🐘 **PostgreSQL + SQLAlchemy** async ORM with Alembic migrations
- 🐳 **Docker Compose** full dev stack (6 services)
- 📈 **Prometheus** metrics at `/metrics`

---

## 📁 Project Structure

```
draftly-ai/
├── api/                    # FastAPI core (routes, models, auth)
│   ├── main.py             # App factory, middleware, lifespan
│   ├── config.py           # Pydantic Settings
│   ├── auth.py             # JWT + bcrypt utilities
│   ├── dependencies.py     # DI: DB session, current user
│   ├── routes/             # webhook, review, rag, chat, auth, jobs, health
│   └── models/             # SQLAlchemy: User, CodeReview, Document
├── review_engine/          # Code Review Pipeline
│   ├── diff_parser.py      # unidiff → FileDiff objects
│   ├── ast_parser.py       # tree-sitter AST extraction
│   ├── security_scanner.py # Bandit wrapper
│   ├── llm_reviewer.py     # LangChain GPT-4o chain
│   ├── github_client.py    # GitHub REST API client
│   └── prompts/            # System + human prompts
├── rag_engine/             # Multimodal RAG
│   ├── ingestion/          # pdf_loader, image_loader, audio_loader
│   ├── embeddings.py       # OpenAI + CLIP embeddings
│   ├── vector_store.py     # Qdrant client wrapper
│   ├── retriever.py        # Hybrid RRF search
│   └── chat_engine.py      # LlamaIndex streaming chat
├── workers/                # Celery tasks
│   ├── celery_app.py       # Celery configuration
│   ├── review_worker.py    # Async review pipeline
│   ├── ingestion_worker.py # Async ingestion pipeline
│   └── mlflow_tracker.py   # MLflow tracking helpers
├── db/
│   ├── base.py             # Async engine + session
│   └── migrations/         # Alembic (env.py)
├── infra/
│   ├── redis/redis.conf
│   ├── qdrant/config.yaml
│   └── postgres/init.sql
├── tests/                  # Pytest test suite
├── docker-compose.yml
├── Dockerfile              # API server
├── Dockerfile.worker       # Celery worker
└── requirements.txt
```

---

## ⚡ Quick Start

### 1. Clone & Configure

```bash
git clone https://github.com/your-org/draftly-ai.git
cd draftly-ai
cp .env.example .env
# Edit .env — fill in OpenAI key, GitHub token, webhook secret
```

### 2. Start the Stack

```bash
docker compose up --build -d
```

Services started:
| Service | URL |
|---------|-----|
| **API** | http://localhost:8000 |
| **API Docs** | http://localhost:8000/docs |
| **MLflow UI** | http://localhost:5000 |
| **Flower (Celery)** | http://localhost:5555 |
| **Qdrant UI** | http://localhost:6333/dashboard |

### 3. Run Alembic Migrations

```bash
docker compose exec api alembic upgrade head
```

### 4. Register & Get a Token

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "you@example.com", "password": "MySecurePass1!"}'

curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "you@example.com", "password": "MySecurePass1!"}'
# → {"access_token": "eyJ...", "refresh_token": "...", "token_type": "bearer"}
```

---

## 📡 API Reference

### Auth
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/auth/register` | Create account |
| `POST` | `/auth/login` | Get JWT tokens |
| `POST` | `/auth/refresh` | Refresh JWT |
| `POST` | `/auth/api-key` | Generate API key |

### RAG Ingestion
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/ingest` | Upload PDF/image/audio |
| `GET` | `/ingest/documents` | List your documents |
| `DELETE`| `/ingest/documents/{id}` | Delete a document |

### Chat (SSE)
```bash
curl -N "http://localhost:8000/chat?query=What+is+our+auth+architecture" \
  -H "Authorization: Bearer <TOKEN>"
# Streams: data: {"token": "Our"}\n\ndata: {"token": " auth"}\n\n...
```

### Code Review
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/webhook/github` | GitHub PR webhook receiver |
| `GET` | `/reviews` | List past reviews |
| `GET` | `/reviews/{id}` | Review detail |
| `GET` | `/jobs/{task_id}` | Celery job status |

---

## 🐙 GitHub Webhook Setup

1. Go to your GitHub repo → **Settings → Webhooks → Add webhook**
2. **Payload URL**: `https://your-domain.com/webhook/github`
3. **Content type**: `application/json`
4. **Secret**: Same value as `GITHUB_WEBHOOK_SECRET` in `.env`
5. **Events**: ✅ Pull requests

Draftly AI will automatically review every opened/updated PR and post inline comments.

---

## 🧪 Running Tests

```bash
# Option A: via Docker
docker compose exec api pytest tests/ -v --tb=short

# Option B: local venv
python -m venv .venv && source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
pytest tests/ -v --tb=short --cov=. --cov-report=term-missing
```

---

## 🔧 Development

```bash
# Local dev with hot reload
uvicorn api.main:app --reload --port 8000

# Start Celery worker locally
celery -A workers.celery_app worker --loglevel=info -Q reviews,ingestion,default

# Generate new Alembic migration
alembic revision --autogenerate -m "add_new_field"
alembic upgrade head
```

---

## 📊 Environment Variables

See [`.env.example`](.env.example) for all variables. Key ones:

| Variable | Description |
|----------|-------------|
| `OPENAI_API_KEY` | Required — GPT-4o + embeddings |
| `GROQ_API_KEY` | Optional — fallback LLM |
| `GITHUB_TOKEN` | Required — post PR comments |
| `GITHUB_WEBHOOK_SECRET` | Required — validate webhooks |
| `SECRET_KEY` | JWT signing secret (≥32 chars) |
| `WHISPER_MODEL` | `base` (fast) / `small` / `medium` |
| `CLIP_MODEL` | `ViT-B/32` (fast) / `ViT-L/14` |

---

## 🏛️ Tech Stack

| Layer | Technology |
|-------|-----------|
| API | FastAPI + Uvicorn + uvloop |
| LLM Orchestration | LangChain + GPT-4o / Groq Llama-3 |
| RAG | LlamaIndex + Qdrant hybrid search |
| Vision | OpenAI CLIP ViT-B/32 |
| Audio | OpenAI Whisper |
| Code Analysis | tree-sitter + Bandit |
| Vector Store | Qdrant (HNSW + BM25 sparse) |
| Task Queue | Celery + Redis |
| Database | PostgreSQL + SQLAlchemy (async) + Alembic |
| Tracking | MLflow |
| Auth | JWT (python-jose) + bcrypt (passlib) |
| Rate Limiting | slowapi |
| Observability | structlog + Prometheus |
| Testing | Pytest + pytest-asyncio + pytest-mock |
| Containers | Docker Compose |

---

## 📄 License

MIT © Draftly AI
