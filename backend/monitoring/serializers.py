from rest_framework import serializers

from .models import CheckResult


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
