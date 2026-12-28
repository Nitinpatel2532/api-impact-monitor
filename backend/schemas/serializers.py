from rest_framework import serializers

from .models import SchemaChange


class SchemaChangeSerializer(serializers.ModelSerializer):
    old_version = serializers.IntegerField(source="old_version.version")
    new_version = serializers.IntegerField(source="new_version.version")
    # Empty when the field does not exist in that version.
    old_types = serializers.SerializerMethodField()
    new_types = serializers.SerializerMethodField()
    detected_at = serializers.DateTimeField(source="new_version.created_at")

    class Meta:
        model = SchemaChange
        fields = [
            "id",
            "field_path",
            "change_type",
            "severity",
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
