import pytest
from django.contrib.auth import get_user_model
from django.db import connection
from rest_framework.test import APIClient

from endpoints.models import Endpoint

LIST_URL = "/api/endpoints/"
DATA = {
    "name": "Products API",
    "url": "https://api.example.com/products",
    "headers": {"X-Api-Key": "secret-key-123"},
}

pytestmark = pytest.mark.django_db


def make_client(user):
    client = APIClient()
    client.default_format = "json"
    client.force_authenticate(user)
    return client


@pytest.fixture
def user_a():
    return get_user_model().objects.create_user("a@example.com", "StrongPass123")


@pytest.fixture
def user_b():
    return get_user_model().objects.create_user("b@example.com", "StrongPass123")


@pytest.fixture
def client_a(user_a):
    return make_client(user_a)


@pytest.fixture
def endpoint_a(user_a):
    return Endpoint.objects.create(user=user_a, **DATA)


@pytest.fixture
def endpoint_b(user_b):
    return Endpoint.objects.create(user=user_b, **{**DATA, "name": "B's API"})


def detail_url(endpoint):
    return f"{LIST_URL}{endpoint.id}/"


def test_login_is_required(endpoint_a):
    client = APIClient()

    assert client.get(LIST_URL).status_code == 401
    assert client.post(LIST_URL, DATA, format="json").status_code == 401
    assert client.get(detail_url(endpoint_a)).status_code == 401


def test_jwt_from_login_gives_access(user_a, endpoint_a):
    client = APIClient()
    login = client.post(
        "/api/auth/login/", {"email": "a@example.com", "password": "StrongPass123"}
    )
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.json()['access']}")

    assert client.get(detail_url(endpoint_a)).status_code == 200


def test_create_uses_logged_in_user_and_defaults(client_a, user_a, user_b):
    response = client_a.post(LIST_URL, {**DATA, "user": user_b.id})

    assert response.status_code == 201
    endpoint = Endpoint.objects.get()
    assert endpoint.user == user_a
    assert endpoint.method == "GET"
    assert endpoint.interval == 5
    assert endpoint.is_active
    assert endpoint.next_check_at is not None


def test_update_and_delete_own_endpoint(client_a, endpoint_a):
    response = client_a.patch(detail_url(endpoint_a), {"interval": 10, "is_active": False})

    assert response.status_code == 200
    endpoint_a.refresh_from_db()
    assert endpoint_a.interval == 10
    assert not endpoint_a.is_active
    # Headers were not in the request, so they must stay the same.
    assert endpoint_a.headers == DATA["headers"]

    assert client_a.delete(detail_url(endpoint_a)).status_code == 204
    assert not Endpoint.objects.exists()


def test_list_shows_only_own_endpoints(client_a, endpoint_a, endpoint_b):
    response = client_a.get(LIST_URL)

    assert [item["id"] for item in response.json()] == [endpoint_a.id]


def test_user_a_cannot_open_edit_or_delete_user_b_endpoint(client_a, endpoint_b):
    url = detail_url(endpoint_b)

    assert client_a.get(url).status_code == 404
    assert client_a.patch(url, {"name": "Hacked"}).status_code == 404
    assert client_a.delete(url).status_code == 404

    endpoint_b.refresh_from_db()
    assert endpoint_b.name == "B's API"


def test_headers_are_encrypted_in_database(endpoint_a):
    with connection.cursor() as cursor:
        cursor.execute("SELECT headers FROM endpoints_endpoint WHERE id = %s", [endpoint_a.id])
        saved_text = cursor.fetchone()[0]

    assert "secret-key-123" not in saved_text
    assert "X-Api-Key" not in saved_text
    endpoint_a.refresh_from_db()
    assert endpoint_a.headers == DATA["headers"]


def test_header_values_are_never_returned(client_a):
    created = client_a.post(LIST_URL, DATA)
    detail = client_a.get(f"{LIST_URL}{created.json()['id']}/")
    listed = client_a.get(LIST_URL)

    for response in (created, detail, listed):
        assert "secret-key-123" not in response.content.decode()
    assert detail.json()["header_names"] == ["X-Api-Key"]


@pytest.mark.parametrize(
    "field, value",
    [
        ("name", ""),
        ("url", "not-a-url"),
        ("url", "ftp://example.com/file"),
        ("method", "DELETE"),
        ("interval", 0),
        ("interval", 1441),
        ("headers", "text"),
        ("headers", {"Bad Name": "x"}),
        ("headers", {"X-Key": "one\r\nX-Other: two"}),
    ],
)
def test_invalid_values_are_rejected(client_a, field, value):
    response = client_a.post(LIST_URL, {**DATA, field: value})

    assert response.status_code == 400
    assert field in response.json()
    assert not Endpoint.objects.exists()
