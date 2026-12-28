import json
import socket
from datetime import timedelta
from io import BytesIO

import pytest
import requests
from django.contrib.auth import get_user_model
from django.core.cache import cache
from requests.adapters import HTTPAdapter

from endpoints import validators
from endpoints.models import Endpoint

PUBLIC_IP = "93.184.216.34"
FAKE_DNS = {
    "api.example.com": [PUBLIC_IP],
    "internal.example.com": ["10.0.0.5"],
    "dummy-api.test": ["172.18.0.9"],
    "mixed.example.com": [PUBLIC_IP, "127.0.0.1"],
}
real_resolve_host = validators.resolve_host


@pytest.fixture(autouse=True)
def reset_rate_limits():
    """The rate limits are counted in the cache."""
    cache.clear()


@pytest.fixture(autouse=True)
def fake_dns(monkeypatch):
    """Tests must not depend on the internet, so example.com hosts are faked."""

    def resolve_host(host):
        if host in FAKE_DNS:
            return FAKE_DNS[host]
        if host.endswith(".example.com"):
            raise socket.gaierror("Unknown host")
        return real_resolve_host(host)

    monkeypatch.setattr(validators, "resolve_host", resolve_host)


@pytest.fixture
def user():
    return get_user_model().objects.create_user("a@example.com", "StrongPass123")


@pytest.fixture
def endpoint(user):
    return Endpoint.objects.create(
        user=user,
        name="Products API",
        url="https://api.example.com/products?page=1",
        headers={"X-Api-Key": "secret-key-123"},
    )


@pytest.fixture
def fake_send(monkeypatch):
    """Replace the network call. Returns the list of calls that were made."""
    calls = []

    def set_reply(status_code=200, error=None, data=None, body=b""):
        def send(self, request, **kwargs):
            calls.append((request, kwargs))
            if error:
                raise error
            response = requests.Response()
            response.status_code = status_code
            response.headers["Location"] = "http://127.0.0.1/"
            response.request = request
            response.url = request.url
            response.raw = BytesIO(body if data is None else json.dumps(data).encode())
            response.elapsed = timedelta(milliseconds=120)
            return response

        monkeypatch.setattr(HTTPAdapter, "send", send)
        return calls

    return set_reply
