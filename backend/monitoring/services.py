"""Checks monitored endpoints, saves the results and tracks incidents."""

from datetime import timedelta
from urllib.parse import urlsplit

import requests
from django.db import transaction
from django.utils import timezone
from requests.adapters import HTTPAdapter

from endpoints.models import Endpoint
from endpoints.validators import UnsafeURLError, get_safe_ip

from .models import CheckResult, Incident

TIMEOUT_SECONDS = 10
FAILURES_TO_OPEN_INCIDENT = 2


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
    """Check one endpoint and save what happened.

    Returns None if the endpoint was deleted while the check was running.
    """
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

    with transaction.atomic():
        # Lock the endpoint, so two checks at the same time cannot open two incidents.
        if not Endpoint.objects.select_for_update().filter(pk=endpoint.pk).first():
            return None
        result.save()
        update_incident(result)
    return result


def update_incident(result):
    """Open an incident after repeated failures and close it on the first success."""
    endpoint = result.endpoint
    open_incidents = endpoint.incidents.filter(resolved_at=None)

    if result.is_success:
        open_incidents.update(resolved_at=result.checked_at)
        return

    latest = list(
        endpoint.results.order_by("-checked_at", "-id")[:FAILURES_TO_OPEN_INCIDENT]
    )
    is_down = len(latest) == FAILURES_TO_OPEN_INCIDENT and not any(
        check.is_success for check in latest
    )
    if is_down and not open_incidents.exists():
        Incident.objects.create(
            endpoint=endpoint,
            started_at=latest[-1].checked_at,  # The first failure, not the latest.
            reason=result.error,
        )


def claim_due_endpoints():
    """Yield each active endpoint whose check time has come.

    next_check_at moves forward before the check starts. If two runs overlap,
    only one of them can update the row, so no endpoint is checked twice.
    """
    due = Endpoint.objects.filter(is_active=True, next_check_at__lte=timezone.now())
    for endpoint_id, interval in list(due.values_list("id", "interval")):
        now = timezone.now()
        # Start from the full minute. Otherwise Beat could come a few milliseconds
        # before next_check_at, and the endpoint would wait one more minute.
        next_check_at = now.replace(second=0, microsecond=0) + timedelta(minutes=interval)
        claimed = Endpoint.objects.filter(
            id=endpoint_id, is_active=True, next_check_at__lte=now
        ).update(next_check_at=next_check_at)
        endpoint = Endpoint.objects.filter(id=endpoint_id).first() if claimed else None
        if endpoint:
            yield endpoint
