# Load the Celery app with Django, so tasks can be sent from anywhere.
from .celery import app as celery_app

__all__ = ["celery_app"]
