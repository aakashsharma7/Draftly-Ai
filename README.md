# Draftly AI 🧠

> **Production-grade unified AI developer platform** combining a **Code Review Pipeline** and a **Multimodal RAG Engine** — with a modern Next.js frontend.

[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?logo=fastapi)](https://fastapi.tiangolo.com)
[![Next.js](https://img.shields.io/badge/Next.js-16-black?logo=next.js)](https://nextjs.org)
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

## 📁 Project Structure

```
Draftly-Ai/
├── frontend/               # Next.js 16 frontend
│   ├── app/                # App Router pages & layouts
│   ├── components/         # UI components (sections, layout, ui)
│   ├── lib/                # Utilities, fonts, Sanity client
│   ├── sanity/             # Sanity CMS schema & config
│   └── public/             # Static assets
│
└── Backend/                # FastAPI backend
    ├── api/                # Routes, models, auth, config
    ├── review_engine/      # Code Review Pipeline
    ├── rag_engine/         # Multimodal RAG
    ├── workers/            # Celery async task workers
    ├── db/                 # SQLAlchemy + Alembic migrations
    ├── infra/              # Redis, Qdrant, Postgres configs
    ├── tests/              # Pytest test suite
    ├── docker-compose.yml
    └── requirements.txt
```

---

## 🚀 Features

### 🖥️ Frontend (Next.js 16)
- Built with **Next.js 16** App Router + **TypeScript**
- Styled with **Tailwind CSS v4** + **Framer Motion** animations
- **Sanity CMS** integration for blog/content
- shadcn/ui component library

### ⚙️ Backend (FastAPI + Python)

#### Code Review Pipeline
- 🔗 **GitHub Webhook** with HMAC-SHA256 validation
- 🌲 **tree-sitter AST** parsing (Python, JS/TS)
- 🔒 **Bandit security scanning**
- 🤖 **LangChain + GPT-4o** (Groq fallback) inline PR comments
- 📚 **RAG-grounded** cross-references your architecture docs

#### Multimodal RAG Engine
- 📄 **PDF** (PyMuPDF), 🖼️ **Image** (CLIP), 🎙️ **Audio** (Whisper)
- 🔍 Hybrid search — dense + sparse (BM25) with RRF fusion
- 💬 **SSE streaming chat** via LlamaIndex
- 🧠 Multi-turn conversation memory

#### Platform
- 🔑 JWT + API Key dual auth with rate limiting
- ⚡ **Celery + Redis** async queues
- 📊 **MLflow** experiment tracking
- 🐘 **PostgreSQL** async ORM + Alembic
- 📈 **Prometheus** metrics at `/metrics`

---

## ⚡ Quick Start

### Frontend

```bash
cd frontend
npm install
npm run dev
# → http://localhost:3000
```

### Backend

```bash
cd Backend
cp .env.example .env
# Fill in OpenAI key, GitHub token, webhook secret
docker compose up --build -d
docker compose exec api alembic upgrade head
# → http://localhost:8000/docs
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
| `GET`  | `/ingest/documents` | List your documents |
| `DELETE` | `/ingest/documents/{id}` | Delete a document |

### Code Review
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/webhook/github` | GitHub PR webhook receiver |
| `GET` | `/reviews` | List past reviews |
| `GET` | `/reviews/{id}` | Review detail |

---

## 🐙 GitHub Webhook Setup

1. Go to your GitHub repo → **Settings → Webhooks → Add webhook**
2. **Payload URL**: `https://your-domain.com/webhook/github`
3. **Content type**: `application/json`
4. **Secret**: Same value as `GITHUB_WEBHOOK_SECRET` in `.env`
5. **Events**: ✅ Pull requests

---

## 🏛️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 16 · TypeScript · Tailwind CSS v4 · Framer Motion |
| CMS | Sanity |
| API | FastAPI · Uvicorn · uvloop |
| LLM | LangChain · GPT-4o · Groq Llama-3 |
| RAG | LlamaIndex · Qdrant hybrid search |
| Vision | OpenAI CLIP ViT-B/32 |
| Audio | OpenAI Whisper |
| Code Analysis | tree-sitter · Bandit |
| Task Queue | Celery · Redis |
| Database | PostgreSQL · SQLAlchemy (async) · Alembic |
| Tracking | MLflow |
| Auth | JWT · bcrypt |
| Observability | structlog · Prometheus |
| Testing | Pytest · pytest-asyncio |
| Containers | Docker Compose |

---

## 📄 License

MIT © Draftly AI
