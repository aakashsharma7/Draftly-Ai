"""FastAPI application factory with middleware, lifespan, and routers."""

import time
import uuid
from contextlib import asynccontextmanager
from typing import Awaitable, Callable

import structlog
from fastapi import FastAPI, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from prometheus_fastapi_instrumentator import Instrumentator
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from api.config import settings
from api.routes import auth, chat, health, jobs, rag, review, webhook
from db.base import dispose_db, init_db

logger = structlog.get_logger(__name__)

# ── Rate Limiter ─────────────────────────────────────────────────────────────
limiter = Limiter(key_func=get_remote_address, default_limits=[f"{settings.rate_limit_per_minute}/minute"])


# ── Lifespan ─────────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Draftly AI starting up", env=settings.app_env)

    # Init DB (creates tables if not exist — Alembic handles prod migrations)
    if settings.app_env == "development":
        await init_db()

    # Init Qdrant collections
    try:
        from rag_engine.vector_store import QdrantStore
        store = QdrantStore()
        store.ensure_collections()
        logger.info("Qdrant collections ready")
    except Exception as e:
        logger.warning("Qdrant init warning", error=str(e))

    # Init MLflow
    try:
        import mlflow
        mlflow.set_tracking_uri(settings.mlflow_tracking_uri)
        logger.info("MLflow tracking configured", uri=settings.mlflow_tracking_uri)
    except Exception as e:
        logger.warning("MLflow init warning", error=str(e))

    yield

    # Shutdown
    logger.info("Draftly AI shutting down")
    await dispose_db()


# ── App Factory ───────────────────────────────────────────────────────────────
def create_app() -> FastAPI:
    app = FastAPI(
        title="Draftly AI",
        description=(
            "Production-grade unified AI developer platform. "
            "Code Review Pipeline + Multimodal RAG Engine."
        ),
        version="1.0.0",
        docs_url="/docs" if not settings.is_production else None,
        redoc_url="/redoc" if not settings.is_production else None,
        lifespan=lifespan,
    )

    # ── Rate limiting ──────────────────────────────────────────────────────
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    # ── CORS ───────────────────────────────────────────────────────────────
    cors_origins = [settings.frontend_url]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Request ID + timing middleware ─────────────────────────────────────
    @app.middleware("http")
    async def request_middleware(request: Request, call_next: Callable[[Request], Awaitable[Response]]):
        request_id = str(uuid.uuid4())
        start = time.monotonic()
        request.state.request_id = request_id

        logger.info(
            "request_start",
            method=request.method,
            path=request.url.path,
            request_id=request_id,
        )

        try:
            response = await call_next(request)
        except Exception as exc:
            logger.error("unhandled_exception", error=str(exc), request_id=request_id)
            response = JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={"detail": "Internal server error"},
            )

        elapsed_ms = round((time.monotonic() - start) * 1000, 2)
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Response-Time"] = f"{elapsed_ms}ms"
        response.headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains; preload"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

        logger.info(
            "request_end",
            status_code=response.status_code,
            elapsed_ms=elapsed_ms,
            request_id=request_id,
        )
        return response

    # ── Prometheus metrics ─────────────────────────────────────────────────
    Instrumentator().instrument(app).expose(app, endpoint="/metrics")

    # ── Routers ────────────────────────────────────────────────────────────
    app.include_router(health.router)
    app.include_router(auth.router)
    app.include_router(webhook.router)
    app.include_router(review.router)
    app.include_router(rag.router)
    app.include_router(chat.router)
    app.include_router(jobs.router)

    return app


app = create_app()
