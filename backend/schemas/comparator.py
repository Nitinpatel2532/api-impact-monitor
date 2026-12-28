"""Compares two schemas from extractor.py and classifies each change."""

from .extractor import ROOT

SEVERITY = {
    "removed": "breaking",
    "type_changed": "breaking",
    "became_null": "warning",
    "integer_to_decimal": "warning",
    "added": "safe",
}


def compare_schemas(old, new):
    """Return a list of {"field_path", "change_type", "severity"}."""
    found = []

    for path in old:
        if path in new:
            found += [(path, change) for change in compare_types(old[path], new[path])]
        elif parent_is_object(path, old, new):
            found.append((path, "removed"))

    for path in new:
        if path not in old and parent_is_object(path, new, old):
            found.append((path, "added"))

    return [
        {"field_path": path, "change_type": change, "severity": SEVERITY[change]}
        for path, change in found
    ]


def compare_types(old_types, new_types):
    """Return the change types of a field that is in both schemas."""
    changes = []
    if "null" in new_types and "null" not in old_types:
        changes.append("became_null")

    old_known = set(old_types) - {"null"}
    unexpected = set(new_types) - {"null"} - old_known
    if "number" in old_known:
        unexpected.discard("integer")  # 5 is fine where 5.5 was fine.

    # If the old value was only null, its real type was never known.
    if old_known and unexpected:
        if unexpected == {"number"} and "integer" in old_known:
            changes.append("integer_to_decimal")
        else:
            changes.append("type_changed")
    return changes


def parent_is_object(path, schema, other_schema):
    """Tell if a path of schema is really missing from other_schema.

    It is missing only if its parent is still an object there. If the parent is
    null or an empty list, we cannot see the field, so we do not guess. If the
    parent is gone or has a new type, only the parent is reported.
    """
    parent = get_parent(path, schema)
    if path == f"{parent}[]":
        return False  # List items are not a field. The list itself is compared.
    return "object" in other_schema.get(parent, [])


def get_parent(path, schema):
    """data.items[].price -> data.items[] -> data.items -> data -> $"""
    while path:
        path = path[:-2] if path.endswith("[]") else path.rpartition(".")[0]
        # A key can contain a dot itself, so go up until the path exists.
        if path in schema:
            return path
    return ROOT


def merge_schemas(old, new):
    """Return the new schema, plus what the new response could not show.

    Without this, a list that is empty for one check would lose its fields, and a
    value that is sometimes null would give the same warning again and again.
    """
    merged = dict(new)
    for path in sorted(old):  # Parents come before their children.
        if path in new:
            if "type_changed" not in compare_types(old[path], new[path]):
                merged[path] = sorted(set(old[path]) | set(new[path]))
            continue

        parent = get_parent(path, old)
        parent_type = "array" if path == f"{parent}[]" else "object"
        is_hidden = parent_type in merged.get(parent, [])
        if is_hidden and not parent_is_object(path, old, new):
            merged[path] = old[path]
    return merged
