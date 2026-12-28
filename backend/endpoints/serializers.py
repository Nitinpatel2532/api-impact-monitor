import re

from rest_framework import serializers

from .models import Endpoint, ImpactMapping
from .validators import UnsafeURLError, get_safe_ip

HEADER_NAME = re.compile(r"[A-Za-z0-9-_]+")


class EndpointSerializer(serializers.ModelSerializer):
    # Headers can hold API keys, so responses show only their names.
    headers = serializers.DictField(
        child=serializers.CharField(max_length=2000),
        write_only=True,
        required=False,
    )
    header_names = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    # The view adds this value. A new endpoint does not have it yet.
    last_checked_at = serializers.DateTimeField(read_only=True, default=None)

    class Meta:
        model = Endpoint
        fields = [
            "id",
            "name",
            "url",
            "method",
            "headers",
            "header_names",
            "interval",
            "is_active",
            "next_check_at",
            "last_checked_at",
            "status",
        ]
        read_only_fields = ["next_check_at"]

    def get_header_names(self, endpoint) -> list[str]:
        return list(endpoint.headers)

    def get_status(self, endpoint) -> str:
        if not endpoint.is_active:
            return "paused"
        if getattr(endpoint, "is_down", False):
            return "down"
        last_is_success = getattr(endpoint, "last_is_success", None)
        if last_is_success is None:
            return "pending"
        # One failure is not an incident yet, but it should not look healthy.
        return "up" if last_is_success else "failing"

    def validate_url(self, value):
        try:
            get_safe_ip(value)
        except UnsafeURLError as error:
            raise serializers.ValidationError(str(error))
        return value

    def validate_headers(self, value):
        for name, header_value in value.items():
            if not HEADER_NAME.fullmatch(name):
                raise serializers.ValidationError(f"Invalid header name: {name!r}")
            # A line break would let someone inject extra headers.
            if "\r" in header_value or "\n" in header_value:
                raise serializers.ValidationError(f"{name} cannot contain a line break.")
        return value


class ImpactMappingSerializer(serializers.ModelSerializer):
    """Needs the endpoint in its context."""

    class Meta:
        model = ImpactMapping
        fields = ["id", "module_name", "field_path"]

    def validate_field_path(self, value):
        # A wrong path would never match a change, and the user would not notice.
        versions = self.context["endpoint"].schema_versions.all()
        if versions and not any(value in version.schema for version in versions):
            raise serializers.ValidationError(
                "This field was not found in the API response. "
                "Write a field inside a list like this: data.items[].price"
            )
        return value

    def validate(self, data):
        if self.context["endpoint"].impact_mappings.filter(**data).exists():
            raise serializers.ValidationError("This module is already mapped to this field.")
        return data
