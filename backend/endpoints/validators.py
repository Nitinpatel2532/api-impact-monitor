"""Blocks URLs that point to localhost, private or internal addresses (SSRF)."""

import ipaddress
import socket
from urllib.parse import urlsplit

from django.conf import settings


class UnsafeURLError(Exception):
    """The URL must not be called. The message is safe to show to the user."""


def resolve_host(host):
    """Return every IPv4 address of a host. We only connect over IPv4."""
    results = socket.getaddrinfo(host, None, socket.AF_INET, socket.SOCK_STREAM)
    return [address[0] for *_, address in results]


def is_public_ip(ip):
    address = ipaddress.ip_address(ip)
    # is_global is False for localhost, private, link-local and reserved ranges.
    return address.is_global and not address.is_multicast


def get_safe_ip(url):
    """Return a public IP for the URL, or raise UnsafeURLError."""
    try:
        parts = urlsplit(url)
        host = parts.hostname
        parts.port  # Reading it raises ValueError when the port is invalid.
    except ValueError:
        raise UnsafeURLError("URL is not valid.")

    if parts.scheme not in ("http", "https") or not host:
        raise UnsafeURLError("URL must start with http:// or https://.")
    if parts.username is not None:
        raise UnsafeURLError("Do not put a username or password in the URL. Use headers.")

    try:
        ips = resolve_host(host)
    except (OSError, UnicodeError):
        raise UnsafeURLError("Could not find this host.")

    is_dummy_api = settings.DEBUG and host == settings.DUMMY_API_HOST
    # A host can have many IPs. One internal IP is enough to block it.
    if not ips or not (is_dummy_api or all(is_public_ip(ip) for ip in ips)):
        raise UnsafeURLError("Local, private and internal addresses are not allowed.")
    return ips[0]
