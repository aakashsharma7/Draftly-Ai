"""Code review list + detail endpoints."""

import uuid

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import select

from api.dependencies import CurrentUser, DBSession
from api.models.review import CodeReview

router = APIRouter(prefix="/reviews", tags=["reviews"])


class ReviewSummary(BaseModel):
    id: uuid.UUID
    repo_full_name: str
    pr_number: int
    pr_title: str | None
    status: str
    celery_task_id: str | None

    class Config:
        from_attributes = True


class ReviewDetail(ReviewSummary):
    result: dict | None
    error_message: str | None
    mlflow_run_id: str | None


@router.get("", response_model=list[ReviewSummary])
async def list_reviews(
    current_user: CurrentUser,
    db: DBSession,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> list[CodeReview]:
    result = await db.execute(
        select(CodeReview)
        .where(CodeReview.user_id == current_user.id)
        .order_by(CodeReview.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return result.scalars().all()


@router.get("/{review_id}", response_model=ReviewDetail)
async def get_review(
    review_id: uuid.UUID,
    current_user: CurrentUser,
    db: DBSession,
) -> CodeReview:
    result = await db.execute(
        select(CodeReview).where(
            CodeReview.id == review_id,
            CodeReview.user_id == current_user.id,
        )
    )
    review = result.scalar_one_or_none()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    return review
