import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from endpoints.models import Endpoint, ImpactMapping
from monitoring.services import check_endpoint
from schemas.impact import find_affected_modules

CHECKOUT = {"module_name": "Checkout page", "field_path": "data.price"}


@pytest.fixture
def client(user):
    client = APIClient()
    client.force_authenticate(user)
    return client


@pytest.fixture
def url(endpoint):
    return f"/api/endpoints/{endpoint.id}/impacts/"


@pytest.mark.parametrize(
    "mapped, changed, is_affected",
    [
        ("data.price", "data.price", True),
        ("data.price", "data", True),
        ("data.price", "$", True),
        ("data", "data.price", True),
        ("$", "data.price", True),
        ("data.items[].price", "data.items", True),
        ("data.items", "data.items[].price", True),
        ("data.price", "data.email", False),
        ("data.price", "data.price_old", False),
        ("data.price_old", "data.price", False),
        ("data.price", "price", False),
    ],
)
def test_matching(mapped, changed, is_affected):
    mappings = [ImpactMapping(module_name="Checkout page", field_path=mapped)]

    modules = find_affected_modules(changed, "breaking", mappings)

    assert modules == (["Checkout page"] if is_affected else [])


def test_modules_are_sorted_and_not_repeated():
    mappings = [
        ImpactMapping(module_name=name, field_path=path)
        for name, path in [("Cart", "data.price"), ("Admin", "data"), ("Cart", "data.qty")]
    ]

    assert find_affected_modules("data", "warning", mappings) == ["Admin", "Cart"]


def test_safe_change_affects_nothing():
    mappings = [ImpactMapping(module_name="Cart", field_path="data")]

    assert find_affected_modules("data.discount", "safe", mappings) == []


@pytest.mark.django_db
def test_add_list_and_delete(client, url):
    created = client.post(url, CHECKOUT, format="json")
    assert created.status_code == 201
    assert client.get(url).json() == [{"id": created.json()["id"], **CHECKOUT}]

    assert client.delete(f"{url}{created.json()['id']}/").status_code == 204
    assert client.get(url).json() == []


@pytest.mark.django_db
@pytest.mark.parametrize("field", ["module_name", "field_path"])
def test_empty_values_are_rejected(client, url, field):
    response = client.post(url, {**CHECKOUT, field: " "}, format="json")

    assert response.status_code == 400
    assert field in response.json()


@pytest.mark.django_db
def test_same_mapping_twice_is_rejected(client, url):
    client.post(url, CHECKOUT, format="json")

    assert client.post(url, CHECKOUT, format="json").status_code == 400
    assert ImpactMapping.objects.count() == 1


@pytest.mark.django_db
def test_path_must_exist_once_a_response_was_seen(client, url, endpoint, fake_send):
    fake_send(200, data={"data": {"items": [{"price": 1}]}})
    check_endpoint(endpoint)

    def add(path):
        return client.post(url, {"module_name": "Cart", "field_path": path}, format="json")

    assert add("data.items.price").status_code == 400
    assert add("data.items[].price").status_code == 201


@pytest.mark.django_db
def test_changes_api_names_the_affected_module(client, url, endpoint, fake_send):
    client.post(url, CHECKOUT, format="json")
    for data in ({"price": 1, "email": "a"}, {"email": None}):
        fake_send(200, data={"data": data})
        check_endpoint(endpoint)

    changes = client.get(f"/api/endpoints/{endpoint.id}/changes/").json()["results"]

    assert {change["field_path"]: change["affected_modules"] for change in changes} == {
        "data.price": ["Checkout page"],
        "data.email": [],
    }


@pytest.mark.django_db
def test_other_users_and_other_endpoints_are_separate(client, user, url, endpoint):
    mapping = ImpactMapping.objects.create(endpoint=endpoint, **CHECKOUT)
    second = Endpoint.objects.create(user=user, name="Second", url=endpoint.url)
    # My own endpoint, but the mapping belongs to another one.
    assert client.delete(f"/api/endpoints/{second.id}/impacts/{mapping.id}/").status_code == 404

    client.force_authenticate(
        get_user_model().objects.create_user("b@example.com", "StrongPass123")
    )
    assert client.get(url).status_code == 404
    assert client.post(url, CHECKOUT, format="json").status_code == 404
    assert client.delete(f"{url}{mapping.id}/").status_code == 404
    assert APIClient().get(url).status_code == 401
    assert ImpactMapping.objects.count() == 1


@pytest.mark.django_db
def test_all_changes_api(client, user, endpoint, fake_send, django_assert_num_queries):
    second = Endpoint.objects.create(user=user, name="Second", url=endpoint.url)
    ImpactMapping.objects.create(endpoint=endpoint, module_name="Cart", field_path="price")
    for item in (endpoint, second):
        for data in ({"price": 1}, {"price": "1", "new": 1}):
            fake_send(200, data=data)
            check_endpoint(item)

    def get(**filters):
        return client.get("/api/changes/", filters).json()["results"]

    # Count, changes with versions, and mappings. Not more queries for more changes.
    with django_assert_num_queries(3):
        assert len(get()) == 4
    breaking = get(severity="breaking")
    assert [(item["endpoint_name"], item["affected_modules"]) for item in breaking] == [
        ("Second", []),  # The mapping belongs to the other endpoint.
        ("Products API", ["Cart"]),
    ]
    assert {item["endpoint"] for item in get(endpoint=second.id)} == {second.id}
    assert client.get("/api/changes/", {"endpoint": "abc"}).status_code == 404

    client.force_authenticate(
        get_user_model().objects.create_user("b@example.com", "StrongPass123")
    )
    assert get() == get(endpoint=endpoint.id) == []
    assert APIClient().get("/api/changes/").status_code == 401
