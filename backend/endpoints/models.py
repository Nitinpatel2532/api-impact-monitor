from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from .fields import EncryptedJSONField


class Endpoint(models.Model):
    class Method(models.TextChoices):
        GET = "GET"
        POST = "POST"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="endpoints",
    )
    name = models.CharField(max_length=100)
    url = models.URLField(max_length=500)
    method = models.CharField(max_length=10, choices=Method.choices, default=Method.GET)
    headers = EncryptedJSONField(default=dict, blank=True)
    interval = models.PositiveIntegerField(
        default=5,
        validators=[MinValueValidator(1), MaxValueValidator(1440)],
        help_text="Minutes between two checks",
    )
    is_active = models.BooleanField(default=True)
    next_check_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.name


class ImpactMapping(models.Model):
    """Tells which module of the user's app uses which field of the response."""

    endpoint = models.ForeignKey(
        Endpoint, on_delete=models.CASCADE, related_name="impact_mappings"
    )
    module_name = models.CharField(max_length=100)
    # Same format as in schemas/extractor.py, for example data.items[].price
    field_path = models.CharField(max_length=500)

    def __str__(self):
        return f"{self.module_name}: {self.field_path}"
