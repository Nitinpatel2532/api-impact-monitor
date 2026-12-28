import socket

import pytest

from endpoints import validators

PUBLIC_IP = "93.184.216.34"
FAKE_DNS = {
    "api.example.com": [PUBLIC_IP],
    "internal.example.com": ["10.0.0.5"],
    "mixed.example.com": [PUBLIC_IP, "127.0.0.1"],
}
real_resolve_host = validators.resolve_host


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
