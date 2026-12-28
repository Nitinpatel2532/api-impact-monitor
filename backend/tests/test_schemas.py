import pytest

from schemas.comparator import compare_schemas
from schemas.extractor import extract_schema, hash_schema


def compare(old, new):
    """Compare two JSON responses. Returns {(path, change type, severity)}."""
    changes = compare_schemas(extract_schema(old), extract_schema(new))
    result = {(c["field_path"], c["change_type"], c["severity"]) for c in changes}
    assert len(result) == len(changes), "The same change was reported twice"
    return result


# Extractor


def test_extract_nested_objects_and_lists():
    data = {"data": {"email": None, "items": [{"price": 10.5, "qty": 5, "new": True}]}}

    assert extract_schema(data) == {
        "$": ["object"],
        "data": ["object"],
        "data.email": ["null"],
        "data.items": ["array"],
        "data.items[]": ["object"],
        "data.items[].new": ["boolean"],
        "data.items[].price": ["number"],
        "data.items[].qty": ["integer"],
    }


def test_extract_joins_all_items_of_a_list():
    schema = extract_schema([{"qty": 5}, {"qty": None}, {"name": "Pen"}])

    assert schema == {
        "$": ["array"],
        "$[]": ["object"],
        "$[].name": ["string"],
        "$[].qty": ["integer", "null"],
    }


@pytest.mark.parametrize(
    "data, expected", [("text", "string"), (None, "null"), ([], "array"), ({}, "object")]
)
def test_extract_simple_responses(data, expected):
    assert extract_schema(data) == {"$": [expected]}


def test_hash_ignores_values_and_key_order_but_not_types():
    first = hash_schema(extract_schema({"price": 100, "name": "Pen"}))

    assert first == hash_schema(extract_schema({"name": "Book", "price": 120}))
    assert first != hash_schema(extract_schema({"name": "Book", "price": "120"}))


# The six rules


@pytest.mark.parametrize(
    "old, new, expected",
    [
        ({"id": 1, "price": 100}, {"id": 1}, {("price", "removed", "breaking")}),
        ({"price": 100}, {"price": "100"}, {("price", "type_changed", "breaking")}),
        ({"email": "a@b.c"}, {"email": None}, {("email", "became_null", "warning")}),
        ({"qty": 5}, {"qty": 5.5}, {("qty", "integer_to_decimal", "warning")}),
        ({"id": 1}, {"id": 1, "discount": 5}, {("discount", "added", "safe")}),
        ({"price": 100}, {"price": 120}, set()),
    ],
    ids=["removed", "type changed", "became null", "decimal", "added", "value only"],
)
def test_rules(old, new, expected):
    assert compare(old, new) == expected
    # The same rule must work deep inside objects and lists.
    nested = {(f"data.items[].{path}", change, level) for path, change, level in expected}
    assert compare({"data": {"items": [old]}}, {"data": {"items": [new]}}) == nested


# Other type changes


@pytest.mark.parametrize(
    "old, new",
    [
        (True, 1),
        (1, True),
        ("5", 5),
        (5.5, "5.5"),
        ({"a": 1}, [1]),
        ([1], {"a": 1}),
        ({"a": 1}, "text"),
    ],
)
def test_type_change_reports_only_the_field_itself(old, new):
    assert compare({"field": old}, {"field": new}) == {("field", "type_changed", "breaking")}


def test_whole_response_changes_type():
    assert compare({"a": 1}, [{"a": 1}]) == {("$", "type_changed", "breaking")}


def test_decimal_to_integer_is_not_a_change():
    assert compare({"price": 10.5}, {"price": 10}) == set()


def test_type_of_list_items_changes():
    assert compare({"ids": [1, 2]}, {"ids": ["1"]}) == {("ids[]", "type_changed", "breaking")}


def test_rename_is_removed_and_added():
    assert compare({"price": 1}, {"cost": 1}) == {
        ("price", "removed", "breaking"),
        ("cost", "added", "safe"),
    }


# Null


@pytest.mark.parametrize("value", ["text", 5, {"city": "Pune"}, [{"id": 1}]])
def test_null_to_value_is_not_a_change(value):
    assert compare({"field": None}, {"field": value}) == set()


def test_null_object_does_not_report_its_fields_as_removed():
    old = {"seller": {"name": "A", "address": {"city": "Pune"}}}

    assert compare(old, {"seller": None}) == {("seller", "became_null", "warning")}


def test_one_null_item_in_a_list_is_a_warning():
    assert compare([{"qty": 1}], [{"qty": 1}, {"qty": None}]) == {
        ("$[].qty", "became_null", "warning")
    }


# Lists


def test_empty_list_is_not_a_change():
    full = {"items": [{"price": 10, "tags": ["new"]}]}

    assert compare(full, {"items": []}) == set()
    assert compare({"items": []}, full) == set()


def test_number_and_order_of_items_do_not_matter():
    old = [{"id": 1}, {"id": 2, "note": "x"}]

    assert compare(old, [{"id": 9, "note": "y"}]) == set()


def test_nested_lists():
    assert compare({"grid": [[1, 2]]}, {"grid": [["1"]]}) == {
        ("grid[][]", "type_changed", "breaking")
    }


# Only the top field is reported when a whole object comes or goes


def test_whole_object_removed_or_added():
    small = {"id": 1}
    big = {"id": 1, "seller": {"name": "A", "address": {"city": "Pune"}}}

    assert compare(big, small) == {("seller", "removed", "breaking")}
    assert compare(small, big) == {("seller", "added", "safe")}


@pytest.mark.parametrize("key", ["app.version", "a.b.c", "tags[]", ".", "नाम"])
def test_unusual_keys(key):
    assert compare({"id": 1, key: 1}, {"id": 1}) == {(key, "removed", "breaking")}
    assert compare({"x": {key: 1}}, {"x": {}}) == {(f"x.{key}", "removed", "breaking")}
