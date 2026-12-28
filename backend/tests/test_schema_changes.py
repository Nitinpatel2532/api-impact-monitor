"""From a check to a saved schema change."""

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from monitoring import services
from monitoring.models import CheckResult
from monitoring.services import check_endpoint
from schemas.comparator import merge_schemas
from schemas.extractor import MAX_DEPTH, extract_schema
from schemas.models import SchemaChange, SchemaVersion

pytestmark = pytest.mark.django_db

PRODUCT = {"data": {"price": 100, "email": "a@b.c", "items": [{"qty": 5}]}}


@pytest.fixture
def check(endpoint, fake_send):
    """Run one check for each response."""

    def run(*responses):
        for data in responses:
            fake_send(200, data=data)
            check_endpoint(endpoint)

    return run


def saved_changes():
    return list(
        SchemaChange.objects.order_by("id").values_list("field_path", "change_type", "severity")
    )


def test_first_response_is_version_1_without_changes(check):
    check(PRODUCT)

    version = SchemaVersion.objects.get()
    assert version.version == 1
    assert version.schema["data.price"] == ["integer"]
    assert saved_changes() == []


def test_same_structure_does_not_create_a_version(check):
    check(PRODUCT, {"data": {**PRODUCT["data"], "price": 120}})

    assert SchemaVersion.objects.count() == 1


def test_removing_price_is_saved_as_breaking(check):
    without_price = {"data": {"email": "a@b.c", "items": [{"qty": 5}]}}
    check(PRODUCT, without_price, without_price)

    assert saved_changes() == [("data.price", "removed", "breaking")]
    change = SchemaChange.objects.get()
    assert (change.old_version.version, change.new_version.version) == (1, 2)


@pytest.mark.parametrize("status_code", [301, 404, 500])
def test_error_responses_are_not_compared(check, endpoint, fake_send, status_code):
    check(PRODUCT)
    fake_send(status_code, data={"error": "Something is wrong"})
    check_endpoint(endpoint)

    assert SchemaVersion.objects.count() == 1


@pytest.mark.parametrize(
    "body",
    [b"<html></html>", b"", b"\xff", b"null", b"[" * 100_000, b'"' + b"a" * 1024 * 1024 + b'"'],
    ids=["html", "empty", "not utf-8", "null", "too deep", "too big"],
)
def test_unusable_body_is_ignored(check, endpoint, fake_send, body):
    check(PRODUCT)
    fake_send(200, body=body)
    check_endpoint(endpoint)

    assert SchemaVersion.objects.count() == 1
    assert CheckResult.objects.filter(is_success=True).count() == 2


@pytest.mark.parametrize("body", [b'{"\\ud800": 1}', b'{"' + b"k" * 70_000 + b'": 1}'])
def test_schema_that_cannot_be_saved_does_not_lose_the_result(check, endpoint, fake_send, body):
    check({"id": 1})
    fake_send(200, body=body)
    check_endpoint(endpoint)

    assert CheckResult.objects.count() == 2
    assert SchemaVersion.objects.count() == 1


def test_value_that_is_sometimes_null_warns_only_once(check):
    check({"email": "a"}, {"email": None}, {"email": "a"}, {"email": None})

    assert saved_changes() == [("email", "became_null", "warning")]
    assert SchemaVersion.objects.count() == 2


def test_decimal_warns_only_once(check):
    check({"qty": 5}, {"qty": 5.5}, {"qty": 5}, {"qty": 5.5})

    assert saved_changes() == [("qty", "integer_to_decimal", "warning")]


def test_removed_field_is_found_after_an_empty_list(check):
    check({"items": [{"id": 1, "price": 5}]}, {"items": []}, {"items": [{"id": 1}]})

    assert saved_changes() == [("items[].price", "removed", "breaking")]


@pytest.mark.parametrize(
    "old, new",
    [
        ({"a": {"b": 1}}, {}),
        ({"a": {"b": 1}}, {"a": "text"}),
        ({"a": [{"b": 1}]}, {"a": {"c": 1}}),
        ({"a": {"b": {"c": 1}}}, {"a": {}}),
    ],
)
def test_merge_forgets_removed_and_replaced_fields(old, new):
    assert merge_schemas(extract_schema(old), extract_schema(new)) == extract_schema(new)


def test_merge_remembers_fields_below_null():
    old = extract_schema({"a": {"b": [{"c": 1}]}})

    merged = merge_schemas(old, extract_schema({"a": None}))

    assert merged == {**old, "a": ["null", "object"]}


def test_very_deep_fields_are_ignored():
    data = 1
    for _ in range(MAX_DEPTH + 50):
        data = {"a": data}

    assert len(extract_schema(data)) == MAX_DEPTH + 1


def test_slow_body_is_ignored(check, endpoint, fake_send, monkeypatch):
    monkeypatch.setattr(services, "TIMEOUT_SECONDS", -1)
    check(PRODUCT)

    assert CheckResult.objects.get().is_success
    assert not SchemaVersion.objects.exists()


def test_changes_api(check, user, endpoint):
    check({"price": 100, "email": "a"}, {"price": "100", "email": "a"}, {"price": "100"})
    url = f"/api/endpoints/{endpoint.id}/changes/"
    client = APIClient()
    assert client.get(url).status_code == 401

    client.force_authenticate(user)
    newest, oldest = client.get(url).json()["results"]
    assert (newest["field_path"], newest["old_types"], newest["new_types"]) == (
        "email",
        ["string"],
        [],
    )
    assert (oldest["field_path"], oldest["old_types"], oldest["new_types"]) == (
        "price",
        ["integer"],
        ["string"],
    )
    assert (oldest["old_version"], oldest["new_version"]) == (1, 2)
    assert oldest["severity"] == "breaking"

    client.force_authenticate(
        get_user_model().objects.create_user("b@example.com", "StrongPass123")
    )
    assert client.get(url).status_code == 404
