import pytest
import requests
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from endpoints.validators import UnsafeURLError, get_safe_ip
from monitoring.models import CheckResult
from monitoring.services import check_endpoint

from .conftest import PUBLIC_IP

BLOCKED_URLS = [
    "http://localhost:8000/",
    "http://127.0.0.1/",
    "http://2130706433/",  # 127.0.0.1 written as one number
    "http://0.0.0.0/",
    "http://10.0.0.1/",
    "http://172.16.0.1/",
    "http://192.168.1.1/",
    "http://100.64.0.1/",
    "http://169.254.169.254/latest/meta-data/",  # cloud server secrets
    "http://224.0.0.1/",
    "http://[::1]/",
    "http://internal.example.com/",
    "http://mixed.example.com/",
    "http://unknown.example.com/",
    "http://user:pass@api.example.com/",
    "http://api.example.com:99999/",
    "ftp://api.example.com/",
]


@pytest.mark.parametrize("url", BLOCKED_URLS)
def test_unsafe_urls_are_blocked(url):
    with pytest.raises(UnsafeURLError):
        get_safe_ip(url)


def test_public_url_is_allowed():
    assert get_safe_ip("https://api.example.com/products") == PUBLIC_IP


def test_dummy_api_is_allowed_only_in_development(settings):
    url = "http://dummy-api.test:9000/products"

    settings.DEBUG = True
    assert get_safe_ip(url) == "172.18.0.9"
    # Every other private host stays blocked in development too.
    with pytest.raises(UnsafeURLError):
        get_safe_ip("http://internal.example.com/")

    settings.DEBUG = False
    with pytest.raises(UnsafeURLError):
        get_safe_ip(url)


@pytest.mark.django_db
def test_private_url_cannot_be_saved(user, endpoint):
    client = APIClient()
    client.force_authenticate(user)
    data = {"name": "Bad", "url": "http://192.168.1.1/admin"}

    created = client.post("/api/endpoints/", data, format="json")
    updated = client.patch(f"/api/endpoints/{endpoint.id}/", data, format="json")

    assert created.status_code == updated.status_code == 400
    assert "url" in created.json()


@pytest.mark.django_db
def test_successful_check_is_saved(endpoint, fake_send):
    calls = fake_send(200)

    check_endpoint(endpoint)

    result = CheckResult.objects.get()
    assert result.endpoint == endpoint
    assert result.is_success
    assert result.status_code == 200
    assert result.response_time_ms >= 0
    assert result.error == ""

    request, options = calls[0]
    # We connect to the checked IP, but the API still sees its own hostname.
    assert request.url == f"https://{PUBLIC_IP}/products?page=1"
    assert request.headers["Host"] == "api.example.com"
    assert request.headers["X-Api-Key"] == "secret-key-123"
    assert options["timeout"] == 10


@pytest.mark.django_db
@pytest.mark.parametrize("status_code", [301, 404, 500])
def test_non_2xx_is_a_failure_and_redirects_are_not_followed(endpoint, fake_send, status_code):
    calls = fake_send(status_code)

    result = check_endpoint(endpoint)

    assert not result.is_success
    assert result.status_code == status_code
    assert str(status_code) in result.error
    assert len(calls) == 1


@pytest.mark.django_db
@pytest.mark.parametrize(
    "error, message",
    [
        (requests.ConnectTimeout(), "No response within 10 seconds."),
        (requests.ReadTimeout(), "No response within 10 seconds."),
        (requests.exceptions.SSLError(), "SSL certificate problem."),
        (requests.ConnectionError(), "Could not connect to the server."),
        (UnicodeError(), "The request could not be sent."),
    ],
)
def test_network_errors_are_saved(endpoint, fake_send, error, message):
    fake_send(error=error)

    check_endpoint(endpoint)

    result = CheckResult.objects.get()
    assert not result.is_success
    assert result.status_code is None
    assert result.response_time_ms is None
    assert result.error == message


@pytest.mark.django_db
def test_url_is_checked_again_before_the_call(endpoint, fake_send):
    # The host was public when it was saved, and points to a private IP now.
    calls = fake_send(200)
    endpoint.url = "http://internal.example.com/"

    result = check_endpoint(endpoint)

    assert not result.is_success
    assert "not allowed" in result.error
    assert calls == []


@pytest.mark.django_db
def test_check_now_api_is_only_for_the_owner(user, endpoint, fake_send):
    fake_send(200)
    url = f"/api/endpoints/{endpoint.id}/check-now/"
    client = APIClient()
    assert client.post(url).status_code == 401

    client.force_authenticate(user)
    response = client.post(url)
    assert response.status_code == 200
    assert response.json()["is_success"] is True

    other = get_user_model().objects.create_user("b@example.com", "StrongPass123")
    client.force_authenticate(other)
    assert client.post(url).status_code == 404
    assert CheckResult.objects.count() == 1
