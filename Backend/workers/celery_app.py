"""Celery application configuration."""

from celery import Celery

from api.config import settings

celery_app = Celery(
    "devmind",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[
        "workers.review_worker",
        "workers.ingestion_worker",
    ],
)

celery_app.conf.update(
    # Serialization
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    # Timezone
    timezone="UTC",
    enable_utc=True,
    # Queues
    task_default_queue="default",
    task_routes={
        "workers.review_worker.run_code_review": {"queue": "reviews"},
        "workers.ingestion_worker.ingest_document_task": {"queue": "ingestion"},
    },
    # Reliability
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    worker_prefetch_multiplier=1,
    # Result expiry (24h)
    result_expires=86400,
    # Retries
    task_max_retries=3,
    task_default_retry_delay=60,
    # Monitoring
    worker_send_task_events=True,
    task_send_sent_event=True,
)
