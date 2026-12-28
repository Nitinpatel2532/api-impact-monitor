from rest_framework import serializers

from .impact import find_affected_modules
from .models import SchemaChange


class SchemaChangeSerializer(serializers.ModelSerializer):
    """Use it with SchemaChange.objects.with_details()."""

    endpoint_name = serializers.CharField(source="endpoint.name")
    old_version = serializers.IntegerField(source="old_version.version")
    new_version = serializers.IntegerField(source="new_version.version")
    # Empty when the field does not exist in that version.
    old_types = serializers.SerializerMethodField()
    new_types = serializers.SerializerMethodField()
    affected_modules = serializers.SerializerMethodField()
    detected_at = serializers.DateTimeField(source="new_version.created_at")

    class Meta:
        model = SchemaChange
        fields = [
            "id",
            "endpoint",
            "endpoint_name",
            "field_path",
            "change_type",
            "severity",
            "affected_modules",
            "old_types",
            "new_types",
            "old_version",
            "new_version",
            "detected_at",
        ]

    def get_old_types(self, change) -> list[str]:
        return change.old_version.schema.get(change.field_path, [])

    def get_new_types(self, change) -> list[str]:
        return change.new_version.schema.get(change.field_path, [])

    def get_affected_modules(self, change) -> list[str]:
        return find_affected_modules(
            change.field_path, change.severity, change.endpoint.impact_mappings.all()
        )
