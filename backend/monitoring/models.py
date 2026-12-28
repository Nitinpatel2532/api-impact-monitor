from django.db import models
from django.utils import timezone


class CheckResult(models.Model):
    endpoint = models.ForeignKey(
        "endpoints.Endpoint",
        on_delete=models.CASCADE,
        related_name="results",
    )
    # Both stay empty when no response came back, for example on a timeout.
    status_code = models.PositiveSmallIntegerField(null=True)
    response_time_ms = models.PositiveIntegerField(null=True)
    is_success = models.BooleanField()
    error = models.CharField(max_length=255, blank=True)
    checked_at = models.DateTimeField(default=timezone.now)

    class Meta:
        # We always read the results of one endpoint, sorted by time.
        indexes = [models.Index(fields=["endpoint", "checked_at"])]

    def __str__(self):
        return f"{self.endpoint_id}: {self.status_code or self.error}"


class Incident(models.Model):
    """One period of time in which an endpoint was down."""

    endpoint = models.ForeignKey(
        "endpoints.Endpoint",
        on_delete=models.CASCADE,
        related_name="incidents",
    )
    started_at = models.DateTimeField()
    # Empty while the endpoint is still down.
    resolved_at = models.DateTimeField(null=True, blank=True)
    reason = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.endpoint_id}: {self.reason}"
