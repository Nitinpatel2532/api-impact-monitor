"""Limits and settings that protect the live site."""

import base64
import json
import os
import subprocess
import sys

import pytest
from rest_framework.test import APIClient

from endpoints.models import Endpoint


@pytest.mark.django_db
@pytest.mark.parametrize("page", ["login", "register"])
def test_password_guessing_is_slowed_down(page):
    client = APIClient()
    data = {"email": "a@example.com", "password": "x"}

    codes = [client.post(f"/api/auth/{page}/", data).status_code for _ in range(21)]

    assert 429 not in codes[:20]
    assert codes[20] == 429


@pytest.mark.django_db
def test_number_of_endpoints_is_limited(user, endpoint, settings):
    settings.MAX_ENDPOINTS_PER_USER = 2
    client = APIClient()
    client.force_authenticate(user)
    data = {"name": "New", "url": "https://api.example.com/"}

    assert client.post("/api/endpoints/", data, format="json").status_code == 201
    response = client.post("/api/endpoints/", data, format="json")

    assert response.status_code == 400
    assert "up to 2" in response.json()["detail"]
    assert Endpoint.objects.count() == 2


def test_live_settings():
    """Load the settings in a new process, as they are on the live site."""
    code = (
        "import django, json; django.setup();"
        "from django.conf import settings as s; from django.urls import get_resolver;"
        "print(json.dumps([s.DEBUG, s.ALLOWED_HOSTS, s.CORS_ALLOWED_ORIGINS,"
        "s.DATABASES['default']['OPTIONS']['ssl_mode'],"
        "s.REST_FRAMEWORK['DEFAULT_RENDERER_CLASSES'],"
        "'admin' in str(get_resolver().url_patterns)]));"
        "from cryptography.fernet import Fernet; Fernet(s.FIELD_ENCRYPTION_KEY)"
    )
    env = {
        **os.environ,
        "DJANGO_SETTINGS_MODULE": "config.settings",
        "DJANGO_DEBUG": "False",
        "DJANGO_ALLOWED_HOSTS": "",
        "RENDER_EXTERNAL_HOSTNAME": "my-api.onrender.com",
        "CORS_ALLOWED_ORIGINS": "https://one.example.com,https://two.example.com",
        "MYSQL_SSL_CA": "/ca.pem",
        "FIELD_ENCRYPTION_KEY": base64.b64encode(b"\xfb\xff" * 16).decode(),  # Has + and /
    }

    output = subprocess.run(
        [sys.executable, "-c", code], env=env, capture_output=True, text=True, check=True
    ).stdout

    assert json.loads(output) == [
        False,
        ["", "my-api.onrender.com"],
        ["https://one.example.com", "https://two.example.com"],
        "VERIFY_IDENTITY",
        ["rest_framework.renderers.JSONRenderer"],
        False,
    ]
