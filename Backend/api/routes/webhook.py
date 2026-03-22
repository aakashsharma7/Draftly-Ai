"""GitHub webhook receiver — HMAC validation + Celery dispatch."""

import hashlib
import hmac
import json

from fastapi import APIRouter, BackgroundTasks, Header, HTTPException, Request, status
from sqlalchemy import select

from api.config import settings
from api.dependencies import DBSession
from api.models.review import CodeReview
from api.models.user import User

router = APIRouter(prefix="/webhook", tags=["webhook"])


def _verify_github_signature(body: bytes, signature_header: str | None) -> bool:
    if not signature_header or not signature_header.startswith("sha256="):
        return False
    expected = "sha256=" + hmac.new(
        settings.github_webhook_secret.encode(), body, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, signature_header)


@router.post("/github", status_code=status.HTTP_202_ACCEPTED)
async def github_webhook(
    request: Request,
    db: DBSession,
    x_hub_signature_256: str | None = Header(default=None),
    x_github_event: str | None = Header(default=None),
) -> dict:
    body = await request.body()

    if not _verify_github_signature(body, x_hub_signature_256):
        raise HTTPException(status_code=401, detail="Invalid webhook signature")

    if x_github_event != "pull_request":
        return {"status": "ignored", "event": x_github_event}

    payload = json.loads(body)
    action = payload.get("action", "")

    # Only process opened/synchronize/reopened PRs
    if action not in ("opened", "synchronize", "reopened"):
        return {"status": "ignored", "action": action}

    pr = payload["pull_request"]
    repo = payload["repository"]["full_name"]
    pr_number = pr["number"]
    pr_title = pr.get("title", "")
    installation_id = payload.get("installation", {}).get("id")

    # Create a DB record (unlinked to user — GitHub App auto-review)
    # For user-linked repos, associate via repo name lookup in future
    review = CodeReview(
        user_id=None,  # webhook-triggered: no authenticated user
        repo_full_name=repo,
        pr_number=pr_number,
        pr_title=pr_title,
        status="pending",
    )
    db.add(review)
    await db.flush()

    # Dispatch Celery task
    from workers.review_worker import run_code_review  # avoid circular import

    task = run_code_review.apply_async(
        kwargs={
            "review_id": str(review.id),
            "repo_full_name": repo,
            "pr_number": pr_number,
            "pr_title": pr_title,
        },
        queue="reviews",
    )
    review.celery_task_id = task.id
    db.add(review)

    return {"status": "accepted", "task_id": task.id, "review_id": str(review.id)}
