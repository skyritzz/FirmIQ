"""Celery application for async task processing."""

from celery import Celery
from core.config import settings

celery_app = Celery(
    "firmiq",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=["ingestion.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    result_expires=3600,
)
