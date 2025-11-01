from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "events_app",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.task_routes = {
    "app.tasks.tickets.*": {"queue": "tickets"},
}

celery_app.autodiscover_tasks(["app.tasks"])

import app.tasks 
