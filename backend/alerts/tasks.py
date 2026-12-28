from celery import shared_task

from . import services


@shared_task
def dispatch_alerts():
    """Beat runs this every minute, so alerts that failed are tried again."""
    for alert_id in services.get_pending_alert_ids():
        send_alert.apply_async(args=[alert_id], expires=60)


@shared_task
def send_alert(alert_id):
    services.send_alert(alert_id)
