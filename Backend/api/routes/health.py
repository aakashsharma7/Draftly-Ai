"""Health check endpoint."""

from fastapi import APIRouter
from sqlalchemy import text

from api.dependencies import DBSession
from api.config import settings

router = APIRouter(tags=["health"])


@router.get("/health")
async def health(db: DBSession) -> dict:
    # DB check
    db_status = "connected"
    try:
        await db.execute(text("SELECT 1"))
    except Exception as e:
        db_status = f"error: {e}"

    # Qdrant check
    qdrant_status = "connected"
    try:
        from qdrant_client import QdrantClient
        client = QdrantClient(host=settings.qdrant_host, port=settings.qdrant_port)
        client.get_collections()
    except Exception as e:
        qdrant_status = f"error: {e}"

    return {
        "status": "ok" if db_status == "connected" and qdrant_status == "connected" else "degraded",
        "db": db_status,
        "qdrant": qdrant_status,
        "env": settings.app_env,
    }
