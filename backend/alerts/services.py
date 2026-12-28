"""Saves alerts and sends them by email."""

import logging

from django.conf import settings
from django.core.mail import send_mail
from django.db.models import F
from django.utils import timezone
from django.utils.html import linebreaks

from schemas.impact import find_affected_modules

from .models import AlertLog

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 5


# Saving: called while a check is being saved, so it must not send anything.


def alert_down(incident):
    save_alert(
        incident.endpoint,
        AlertLog.Type.DOWN,
        incident.id,
        "API is down",
        f"Down since: {format_time(incident.started_at)}\nReason: {incident.reason}",
    )


def alert_recovered(incident):
    save_alert(
        incident.endpoint,
        AlertLog.Type.RECOVERED,
        incident.id,
        "API is up again",
        f"Down since: {format_time(incident.started_at)}\n"
        f"Up again at: {format_time(incident.resolved_at)}\n"
        f"Reason: {incident.reason}",
    )


def alert_breaking_changes(endpoint, changes):
    """Put all breaking changes of one new schema version in one email."""
    breaking = [change for change in changes if change.severity == "breaking"]
    if not breaking:
        return

    mappings = list(endpoint.impact_mappings.all())
    lines = []
    for change in breaking:
        modules = find_affected_modules(change.field_path, change.severity, mappings)
        lines.append(f"- {change.field_path}: {describe(change)}")
        lines.append(f"  Affected modules: {', '.join(modules) or 'none mapped'}")

    save_alert(
        endpoint,
        AlertLog.Type.BREAKING_CHANGE,
        breaking[0].new_version_id,
        "Breaking change",
        "\n".join(lines),
    )


def describe(change):
    if change.change_type == "removed":
        return "removed"
    old_types = " or ".join(change.old_version.schema[change.field_path])
    new_types = " or ".join(change.new_version.schema[change.field_path])
    return f"type changed from {old_types} to {new_types}"


def format_time(value):
    return timezone.localtime(value).strftime("%d %b %Y, %H:%M %Z")


def save_alert(endpoint, alert_type, event_id, title, details):
    name = " ".join(endpoint.name.split())  # A subject cannot have line breaks.
    AlertLog.objects.get_or_create(
        event_key=f"{alert_type.value}:{event_id}",
        defaults={
            "user_id": endpoint.user_id,
            "endpoint": endpoint,
            "alert_type": alert_type,
            "subject": f"[API Monitor] {title}: {name}",
            "message": f"{title}: {name}\n{endpoint.method} {endpoint.url}\n\n{details}\n",
        },
    )


# Sending


def get_pending_alert_ids():
    pending = AlertLog.objects.filter(status=AlertLog.Status.PENDING)
    return list(pending.order_by("id").values_list("id", flat=True))


def send_alert(alert_id):
    """Send one alert. Returns True if this call sent the email."""
    # Only one task can move the alert from pending to sending.
    claimed = AlertLog.objects.filter(id=alert_id, status=AlertLog.Status.PENDING).update(
        status=AlertLog.Status.SENDING, attempts=F("attempts") + 1
    )
    alert = AlertLog.objects.select_related("user").filter(id=alert_id).first()
    if not claimed or not alert:
        return False

    try:
        send_mail(
            alert.subject,
            alert.message,
            settings.DEFAULT_FROM_EMAIL,
            [alert.user.email],
            # Same text as HTML. autoescape: the API name and URL come from the user.
            html_message=linebreaks(alert.message, autoescape=True),
        )
    except Exception:  # SMTP and Brevo raise different errors. Any of them means retry.
        logger.exception("Could not send alert %s", alert.id)
        can_retry = alert.attempts < MAX_ATTEMPTS
        alert.status = AlertLog.Status.PENDING if can_retry else AlertLog.Status.FAILED
    else:
        alert.status = AlertLog.Status.SENT
        alert.sent_at = timezone.now()
    alert.save(update_fields=["status", "sent_at"])
    return alert.status == AlertLog.Status.SENT
