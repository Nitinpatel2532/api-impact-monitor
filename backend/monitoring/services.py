"""Makes the HTTP call to a monitored endpoint and saves the result."""

from urllib.parse import urlsplit

import requests
from requests.adapters import HTTPAdapter

from endpoints.validators import UnsafeURLError, get_safe_ip

from .models import CheckResult

TIMEOUT_SECONDS = 10


class HostnameAdapter(HTTPAdapter):
    """Checks the SSL certificate against the hostname when we connect to an IP."""

    def __init__(self, hostname):
        self.hostname = hostname
        super().__init__()

    def init_poolmanager(self, *args, **kwargs):
        kwargs["server_hostname"] = self.hostname
        kwargs["assert_hostname"] = self.hostname
        super().init_poolmanager(*args, **kwargs)


def call_url(method, url, headers):
    """Call the URL without following redirects. Only the headers are downloaded."""
    ip = get_safe_ip(url)

    # Connect to the exact IP we just checked. With the hostname, requests would
    # look up DNS again, and that second answer could be an internal IP.
    parts = urlsplit(url)
    hostname = parts.hostname.encode("idna").decode()
    port = f":{parts.port}" if parts.port else ""
    ip_url = parts._replace(netloc=f"{ip}{port}", fragment="").geturl()

    with requests.Session() as session:
        session.trust_env = False  # Ignore proxy settings of the server.
        session.mount("https://", HostnameAdapter(hostname))
        with session.request(
            method,
            ip_url,
            headers={**headers, "Host": f"{hostname}{port}"},
            timeout=TIMEOUT_SECONDS,
            allow_redirects=False,
            stream=True,
        ) as response:
            return response


def check_endpoint(endpoint):
    """Check one endpoint and save what happened."""
    result = CheckResult(endpoint=endpoint, is_success=False)
    try:
        response = call_url(endpoint.method, endpoint.url, endpoint.headers)
    except UnsafeURLError as error:
        result.error = str(error)
    except requests.Timeout:
        result.error = f"No response within {TIMEOUT_SECONDS} seconds."
    except requests.exceptions.SSLError:
        result.error = "SSL certificate problem."
    except requests.ConnectionError:
        result.error = "Could not connect to the server."
    except (requests.RequestException, UnicodeError):
        result.error = "The request could not be sent."
    else:
        result.status_code = response.status_code
        result.response_time_ms = round(response.elapsed.total_seconds() * 1000)
        result.is_success = 200 <= response.status_code < 300
        if not result.is_success:
            result.error = f"Expected a 2xx status, got {response.status_code}."
    result.save()
    return result
