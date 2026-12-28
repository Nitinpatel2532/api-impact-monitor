from rest_framework import serializers

from .models import CheckResult, Incident


class CheckResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = CheckResult
        fields = [
            "id",
            "status_code",
            "response_time_ms",
            "is_success",
            "error",
            "checked_at",
        ]


class IncidentSerializer(serializers.ModelSerializer):
    endpoint_name = serializers.CharField(source="endpoint.name")

    class Meta:
        model = Incident
        fields = ["id", "endpoint", "endpoint_name", "started_at", "resolved_at", "reason"]
