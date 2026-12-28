from django.core.management.base import BaseCommand

from alerts.services import get_pending_alert_ids, send_alert
from monitoring.services import check_endpoint, claim_due_endpoints


class Command(BaseCommand):
    help = "Check every endpoint that is due and send alerts, without Celery."

    def handle(self, *args, **options):
        count = 0
        for endpoint in claim_due_endpoints():
            result = check_endpoint(endpoint)
            if result is None:
                continue
            count += 1
            self.stdout.write(f"Endpoint {endpoint.id}: {'OK' if result.is_success else 'FAILED'}")
        self.stdout.write(f"Checked {count} endpoint(s).")

        sent = sum(send_alert(alert_id) for alert_id in get_pending_alert_ids())
        self.stdout.write(f"Sent {sent} alert(s).")
