"""Checks monitored endpoints, saves the results and tracks incidents."""

import json
import logging
import time
from datetime import timedelta
from urllib.parse import urlsplit

import requests
from django.db import DatabaseError, transaction
from django.utils import timezone
from requests.adapters import HTTPAdapter

from alerts.services import alert_breaking_changes, alert_down, alert_recovered
from endpoints.models import Endpoint
from endpoints.validators import UnsafeURLError, get_safe_ip
from schemas.services import save_schema

from .models import CheckResult, Incident

logger = logging.getLogger(__name__)

TIMEOUT_SECONDS = 10
MAX_BODY_BYTES = 1024 * 1024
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
    """Call the URL without following redirects.

    Returns the response and its JSON. The JSON is None if it cannot be compared.
    """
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
            return response, read_json(response) if is_2xx(response) else None


def is_2xx(response):
    return 200 <= response.status_code < 300


def read_json(response):
    """Return the parsed body, or None if it is too big, too slow or not JSON."""
    body = b""
    deadline = time.monotonic() + TIMEOUT_SECONDS
    try:
        for chunk in response.iter_content(chunk_size=64 * 1024):
            body += chunk
            if len(body) > MAX_BODY_BYTES or time.monotonic() > deadline:
                return None
        return json.loads(body)
    except (requests.RequestException, ValueError, RecursionError):
        return None


def check_endpoint(endpoint):
    """Check one endpoint and save what happened.

    Returns None if the endpoint was deleted while the check was running.
    """
    result = CheckResult(endpoint=endpoint, is_success=False)
    data = None
    try:
        response, data = call_url(endpoint.method, endpoint.url, endpoint.headers)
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
        result.is_success = is_2xx(response)
        if not result.is_success:
            result.error = f"Expected a 2xx status, got {response.status_code}."

    with transaction.atomic():
        # Lock the endpoint, so two checks at the same time cannot open two incidents.
        if not Endpoint.objects.select_for_update().filter(pk=endpoint.pk).first():
            return None
        result.save()
        update_incident(result)
        if data is not None:
            save_schema_safely(endpoint, data)
    return result


def save_schema_safely(endpoint, data):
    """A response we cannot save must not stop the up/down monitoring."""
    try:
        with transaction.atomic():  # On an error, only the schema is rolled back.
            changes = save_schema(endpoint, data)
            alert_breaking_changes(endpoint, changes)
    except (DatabaseError, UnicodeError):
        logger.exception("Could not save the schema of endpoint %s", endpoint.id)


def update_incident(result):
    """Open an incident after repeated failures and close it on the first success."""
    endpoint = result.endpoint
    open_incidents = endpoint.incidents.filter(resolved_at=None)

    if result.is_success:
        for incident in open_incidents:
            incident.resolved_at = result.checked_at
            incident.save(update_fields=["resolved_at"])
            alert_recovered(incident)
        return

    latest = list(
        endpoint.results.order_by("-checked_at", "-id")[:FAILURES_TO_OPEN_INCIDENT]
    )
    is_down = len(latest) == FAILURES_TO_OPEN_INCIDENT and not any(
        check.is_success for check in latest
    )
    if is_down and not open_incidents.exists():
        incident = Incident.objects.create(
            endpoint=endpoint,
            started_at=latest[-1].checked_at,  # The first failure, not the latest.
            reason=result.error,
        )
        alert_down(incident)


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
