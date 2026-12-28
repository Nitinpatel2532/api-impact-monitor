"""Finds the app modules that a schema change can break."""

from .extractor import ROOT


def find_affected_modules(field_path, severity, mappings):
    """Return the sorted names of the modules that use the changed field."""
    if severity == "safe":
        return []  # Old code does not read a new field, so nothing can break.

    return sorted(
        {
            mapping.module_name
            for mapping in mappings
            # "data" was removed, and the module uses "data.price".
            if is_same_or_inside(mapping.field_path, field_path)
            # "data.price" was removed, and the module uses all of "data".
            or is_same_or_inside(field_path, mapping.field_path)
        }
    )


def is_same_or_inside(path, parent):
    """data.price is inside data, but data.price_old is not inside data.price."""
    return parent in (ROOT, path) or path.startswith((f"{parent}.", f"{parent}[]"))
