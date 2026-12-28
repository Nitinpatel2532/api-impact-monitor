from celery import shared_task

from alerts.tasks import dispatch_alerts
from endpoints.models import Endpoint

from . import services


@shared_task
def dispatch_due_checks():
    """Beat runs this every minute. It only fills the queue, so it is fast."""
    for endpoint in services.claim_due_endpoints():
        # If the worker was off for long, skip old checks instead of running them all.
        check_endpoint.apply_async(args=[endpoint.id], expires=endpoint.interval * 60)


@shared_task
def check_endpoint(endpoint_id):
    # The endpoint may have been paused or deleted while the task was in the queue.
    endpoint = Endpoint.objects.filter(id=endpoint_id, is_active=True).first()
    if endpoint:
        services.check_endpoint(endpoint)
        dispatch_alerts()  # Send a new alert now, without waiting for Beat.
