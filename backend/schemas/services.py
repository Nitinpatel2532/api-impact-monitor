"""Saves a new schema version and its changes when a response changes."""

from .comparator import compare_schemas, merge_schemas
from .extractor import extract_schema, hash_schema
from .models import SchemaChange, SchemaVersion


def save_schema(endpoint, data):
    """Compare a JSON response with the latest version. Returns the new changes."""
    schema = extract_schema(data)
    latest = endpoint.schema_versions.order_by("-version").first()

    if latest is None:
        # The first response is only the starting point, there is nothing to compare.
        SchemaVersion.objects.create(
            endpoint=endpoint, version=1, schema=schema, schema_hash=hash_schema(schema)
        )
        return []

    merged = merge_schemas(latest.schema, schema)
    merged_hash = hash_schema(merged)
    if merged_hash == latest.schema_hash:
        return []

    new_version = SchemaVersion.objects.create(
        endpoint=endpoint,
        version=latest.version + 1,
        schema=merged,
        schema_hash=merged_hash,
    )
    changes = [
        SchemaChange(
            endpoint=endpoint, old_version=latest, new_version=new_version, **change
        )
        for change in compare_schemas(latest.schema, schema)
    ]
    SchemaChange.objects.bulk_create(changes)
    return changes
