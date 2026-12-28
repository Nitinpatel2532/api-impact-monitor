"""Converts a JSON response into field paths and types. Values are not kept.

{"data": {"items": [{"price": 10}]}} becomes:

    $                    ["object"]      ($ is the whole response)
    data                 ["object"]
    data.items           ["array"]
    data.items[]         ["object"]      ([] means every item of the list)
    data.items[].price   ["integer"]
"""

import hashlib
import json

ROOT = "$"
MAX_DEPTH = 30  # Deeper fields are ignored, so a strange response cannot fill the memory.


def get_type(value):
    if value is None:
        return "null"
    # In Python True is also an int, so bool must be checked first.
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    return "object"


def extract_schema(data):
    """Return {field path: sorted list of types}.

    A path can have many types, because items of one list can differ:
    [{"qty": 5}, {"qty": null}] gives ["integer", "null"].
    """
    types_by_path = {}
    to_visit = [(ROOT, data, 0)]

    while to_visit:
        path, value, depth = to_visit.pop()
        types_by_path.setdefault(path, set()).add(get_type(value))
        if depth == MAX_DEPTH:
            continue

        if isinstance(value, dict):
            for key, child in value.items():
                child_path = key if path == ROOT else f"{path}.{key}"
                to_visit.append((child_path, child, depth + 1))
        elif isinstance(value, list):
            # All items share one path, so 100 items do not create 100 paths.
            to_visit.extend((f"{path}[]", item, depth + 1) for item in value)

    return {path: sorted(types) for path, types in sorted(types_by_path.items())}


def hash_schema(schema):
    """The same schema always gives the same hash, whatever the key order is."""
    return hashlib.sha256(json.dumps(schema, sort_keys=True).encode()).hexdigest()
