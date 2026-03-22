"""Async Celery task — orchestrates the full code review pipeline."""

from __future__ import annotations

import asyncio
import time
import uuid

import mlflow
from celery import Task
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from workers.celery_app import celery_app


class DBTask(Task):
    """Base task that provides a sync SQLAlchemy session."""
    _session = None

    def get_sync_session(self):
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker
        from api.config import settings

        engine = create_engine(settings.sync_database_url)
        SessionLocal = sessionmaker(bind=engine)
        return SessionLocal()


@celery_app.task(
    bind=True,
    base=DBTask,
    name="workers.review_worker.run_code_review",
    max_retries=3,
    default_retry_delay=60,
    time_limit=300,
    soft_time_limit=240,
)
def run_code_review(
    self,
    review_id: str,
    repo_full_name: str,
    pr_number: int,
    pr_title: str,
) -> dict:
    """
    Full code review pipeline:
    1. Fetch PR diff from GitHub
    2. Parse diff → FileDiff objects
    3. AST parse added code (tree-sitter)
    4. Security scan (Bandit)
    5. Retrieve project context from Qdrant (RAG)
    6. LLM review via LangChain + GPT-4o
    7. Post inline comments to GitHub PR
    8. Update DB record + log to MLflow
    """
    from api.config import settings
    from api.models.review import CodeReview
    from review_engine.diff_parser import parse_diff
    from review_engine.ast_parser import parse_diff_files
    from review_engine.security_scanner import scan_file_diffs
    from review_engine.llm_reviewer import run_review
    from review_engine.github_client import get_pr_diff, post_review, build_review_body

    db = self.get_sync_session()
    start_time = time.time()

    # Mark running
    db.execute(
        update(CodeReview).where(CodeReview.id == uuid.UUID(review_id)).values(status="running")
    )
    db.commit()

    try:
        mlflow.set_tracking_uri(settings.mlflow_tracking_uri)
        mlflow.set_experiment("code_reviews")

        with mlflow.start_run(run_name=f"{repo_full_name}#{pr_number}") as run:
            mlflow.set_tags({"repo": repo_full_name, "pr": str(pr_number)})

            # 1. Fetch diff
            raw_diff = asyncio.run(get_pr_diff(repo_full_name, pr_number))
            mlflow.log_param("diff_length", len(raw_diff))

            # 2. Parse diff
            file_diffs = parse_diff(raw_diff)
            mlflow.log_metric("changed_files", len(file_diffs))

            # 3. AST parse
            ast_results = parse_diff_files(file_diffs)
            ast_context = "\n\n".join(
                f"### {fname}\n{result.to_context_block()}"
                for fname, result in ast_results.items()
            )

            # 4. Security scan
            security_results = scan_file_diffs(file_diffs)
            security_context = "\n\n".join(
                f"### {fname}\n{result.to_context_block()}"
                for fname, result in security_results.items()
            )
            total_issues = sum(len(r.issues) for r in security_results.values())
            mlflow.log_metric("security_issues", total_issues)

            # 5. RAG context retrieval
            from rag_engine.retriever import retrieve_for_review
            rag_context = asyncio.run(retrieve_for_review(
                repo_name=repo_full_name,
                query=pr_title,
            ))

            # 6. Diff context
            diff_context = "\n\n".join(fd.to_context_block() for fd in file_diffs)

            # 7. LLM review
            review_result = asyncio.run(run_review(
                diff_context=diff_context,
                ast_context=ast_context,
                security_context=security_context,
                rag_context=rag_context,
                pr_title=pr_title,
                repo_name=repo_full_name,
            ))

            mlflow.log_metrics({
                "review_score": float(review_result.score),
                "inline_comments": float(len(review_result.inline_comments)),
                "security_flags": float(len(review_result.security_flags)),
                "approved": float(review_result.approved),
                "duration_seconds": time.time() - start_time,
            })

            # 8. Post to GitHub
            # Need HEAD SHA — fetch PR metadata
            from review_engine.github_client import get_pull_request, get_pr_diff
            pr_info = asyncio.run(get_pull_request(repo_full_name, pr_number))
            inline = [
                {
                    "path": c.filename,
                    "line": c.line,
                    "body": f"**[{c.severity.upper()}]** {c.body}",
                }
                for c in review_result.inline_comments
            ]
            summary_body = build_review_body(review_result)
            event = "APPROVE" if review_result.approved else "REQUEST_CHANGES"

            asyncio.run(post_review(
                repo=repo_full_name,
                pr_number=pr_number,
                commit_sha=pr_info.head_sha,
                body=summary_body,
                inline_comments=inline,
                event=event,
            ))

            # 9. DB update
            result_payload = {
                "score": review_result.score,
                "summary": review_result.summary,
                "approved": review_result.approved,
                "inline_comment_count": len(review_result.inline_comments),
                "security_flags": review_result.security_flags,
            }
            db.execute(
                update(CodeReview)
                .where(CodeReview.id == uuid.UUID(review_id))
                .values(
                    status="completed",
                    result=result_payload,
                    mlflow_run_id=run.info.run_id,
                )
            )
            db.commit()

        return result_payload

    except Exception as exc:
        db.execute(
            update(CodeReview)
            .where(CodeReview.id == uuid.UUID(review_id))
            .values(status="failed", error_message=str(exc))
        )
        db.commit()
        raise self.retry(exc=exc)
    finally:
        db.close()
