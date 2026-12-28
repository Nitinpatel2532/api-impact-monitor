from django.conf import settings
from django.db import models
from django.utils import timezone


class AlertLog(models.Model):
    """One email to the user. It is saved first and sent later by a separate task."""

    class Type(models.TextChoices):
        DOWN = "down"
        RECOVERED = "recovered"
        BREAKING_CHANGE = "breaking_change"

    class Status(models.TextChoices):
        PENDING = "pending"
        SENDING = "sending"
        SENT = "sent"
        FAILED = "failed"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="alerts"
    )
    endpoint = models.ForeignKey(
        "endpoints.Endpoint", on_delete=models.CASCADE, related_name="alerts"
    )
    alert_type = models.CharField(max_length=20, choices=Type.choices)
    # For example "down:5" for incident 5. Unique, so one event gives one email.
    event_key = models.CharField(max_length=50, unique=True)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.PENDING, db_index=True
    )
    attempts = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(default=timezone.now)
    sent_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.event_key}: {self.status}"
