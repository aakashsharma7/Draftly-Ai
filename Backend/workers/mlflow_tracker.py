"""MLflow tracking service wrapper for reviews and RAG queries."""

from __future__ import annotations

from contextlib import contextmanager
from typing import Any, Generator

import mlflow

from api.config import settings


def setup_mlflow() -> None:
    mlflow.set_tracking_uri(settings.mlflow_tracking_uri)


@contextmanager
def track_review(
    repo: str,
    pr_number: int,
    experiment_name: str = "code_reviews",
) -> Generator[mlflow.ActiveRun, None, None]:
    """Context manager for tracking a code review run in MLflow."""
    mlflow.set_experiment(experiment_name)
    with mlflow.start_run(run_name=f"{repo}#{pr_number}") as run:
        mlflow.set_tags({
            "repo": repo,
            "pr_number": str(pr_number),
            "engine": "devmind_review",
        })
        yield run


@contextmanager
def track_rag_query(
    query_preview: str,
    session_id: str,
    experiment_name: str = "rag_queries",
) -> Generator[mlflow.ActiveRun, None, None]:
    """Context manager for tracking a RAG chat query in MLflow."""
    mlflow.set_experiment(experiment_name)
    with mlflow.start_run(run_name=f"rag_{session_id[:8]}") as run:
        mlflow.set_tags({
            "session_id": session_id,
            "query_preview": query_preview[:100],
            "engine": "devmind_rag",
        })
        yield run


def log_review_metrics(
    score: int,
    comment_count: int,
    security_flag_count: int,
    approved: bool,
    run_id: str | None = None,
) -> None:
    with mlflow.start_run(run_id=run_id) if run_id else mlflow.start_run():
        mlflow.log_metrics({
            "review_score": float(score),
            "inline_comment_count": float(comment_count),
            "security_flag_count": float(security_flag_count),
            "approved": float(approved),
        })


def log_ingestion_metrics(
    doc_type: str,
    chunk_count: int,
    file_size_bytes: int,
    duration_seconds: float,
) -> None:
    mlflow.set_experiment("document_ingestion")
    with mlflow.start_run(run_name=f"ingest_{doc_type}"):
        mlflow.log_params({"doc_type": doc_type})
        mlflow.log_metrics({
            "chunk_count": float(chunk_count),
            "file_size_mb": file_size_bytes / (1024 * 1024),
            "duration_seconds": duration_seconds,
        })
