from django.db import models
from django.utils import timezone


class SchemaVersion(models.Model):
    """The structure of an endpoint's response. A new row is added when it changes."""

    endpoint = models.ForeignKey(
        "endpoints.Endpoint",
        on_delete=models.CASCADE,
        related_name="schema_versions",
    )
    version = models.PositiveIntegerField()
    schema = models.JSONField()
    schema_hash = models.CharField(max_length=64)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["endpoint", "version"], name="unique_version_per_endpoint"
            )
        ]

    def __str__(self):
        return f"{self.endpoint_id}: v{self.version}"


class SchemaChangeQuerySet(models.QuerySet):
    def with_details(self):
        """Load all that SchemaChangeSerializer needs, without a query per change."""
        return self.select_related("endpoint", "old_version", "new_version").prefetch_related(
            "endpoint__impact_mappings"
        )


class SchemaChange(models.Model):
    """One difference between two versions. See SEVERITY in comparator.py."""

    endpoint = models.ForeignKey(
        "endpoints.Endpoint",
        on_delete=models.CASCADE,
        related_name="schema_changes",
    )
    old_version = models.ForeignKey(SchemaVersion, on_delete=models.CASCADE, related_name="+")
    new_version = models.ForeignKey(
        SchemaVersion, on_delete=models.CASCADE, related_name="changes"
    )
    field_path = models.TextField()
    change_type = models.CharField(max_length=30)
    severity = models.CharField(max_length=10)

    objects = SchemaChangeQuerySet.as_manager()

    def __str__(self):
        return f"{self.field_path}: {self.change_type} ({self.severity})"
