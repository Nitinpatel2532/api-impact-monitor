import re

from rest_framework import serializers

from .models import Endpoint

HEADER_NAME = re.compile(r"[A-Za-z0-9-_]+")


class EndpointSerializer(serializers.ModelSerializer):
    # Headers can hold API keys, so responses show only their names.
    headers = serializers.DictField(
        child=serializers.CharField(max_length=2000),
        write_only=True,
        required=False,
    )
    header_names = serializers.SerializerMethodField()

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
        ]
        read_only_fields = ["next_check_at"]

    def get_header_names(self, endpoint) -> list[str]:
        return list(endpoint.headers)

    def validate_url(self, value):
        # URLField also accepts ftp://, but we only monitor HTTP APIs.
        if not value.lower().startswith(("http://", "https://")):
            raise serializers.ValidationError("URL must start with http:// or https://.")
        return value

    def validate_headers(self, value):
        for name, header_value in value.items():
            if not HEADER_NAME.fullmatch(name):
                raise serializers.ValidationError(f"Invalid header name: {name!r}")
            # A line break would let someone inject extra headers.
            if "\r" in header_value or "\n" in header_value:
                raise serializers.ValidationError(f"{name} cannot contain a line break.")
        return value
