"""Jobs status endpoint — poll Celery AsyncResult."""

import uuid

from celery.result import AsyncResult
from fastapi import APIRouter, HTTPException

from api.dependencies import CurrentUser
from workers.celery_app import celery_app

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.get("/{task_id}")
async def get_job_status(task_id: str, current_user: CurrentUser) -> dict:
    """Poll async Celery task status by task ID."""
    try:
        result = AsyncResult(task_id, app=celery_app)
    except Exception:
        raise HTTPException(status_code=404, detail="Task not found")

    response: dict = {
        "task_id": task_id,
        "status": result.status,  # PENDING | STARTED | SUCCESS | FAILURE | RETRY
    }

    if result.status == "SUCCESS":
        response["result"] = result.result
    elif result.status == "FAILURE":
        response["error"] = str(result.result)
    elif result.status == "STARTED":
        response["meta"] = result.info  # progress metadata if set

    return response
