from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "tor_analysis",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND
)

celery_app.conf.task_routes = {
    "app.tasks.analyze_pcap": "analysis",
    "app.tasks.correlation": "correlation",
    "app.tasks.ml_inference": "ml",
}

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)
