from datetime import datetime, timedelta

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

from endpoints.models import Endpoint, ImpactMapping
from monitoring.models import CheckResult, Incident
from monitoring.services import check_endpoint

URL = "/api/analytics/summary/"

pytestmark = pytest.mark.django_db


@pytest.fixture
def client(user):
    client = APIClient()
    client.force_authenticate(user)
    return client


@pytest.fixture
def now(monkeypatch):
    """Tests at the start or end of an hour must not behave differently."""
    now = datetime(2030, 1, 10, 15, 40, tzinfo=timezone.get_current_timezone())
    monkeypatch.setattr(timezone, "now", lambda: now)
    return now


def add_result(endpoint, checked_at, is_success=True, response_time_ms=100):
    CheckResult.objects.create(
        endpoint=endpoint,
        checked_at=checked_at,
        is_success=is_success,
        response_time_ms=response_time_ms,
    )


def test_login_is_required():
    assert APIClient().get(URL).status_code == 401


def test_new_user_gets_empty_numbers(client):
    data = client.get(URL).json()

    assert data["total_endpoints"] == data["down_endpoints"] == 0
    assert data["uptime_percent"] is None
    assert data["average_response_time_ms"] is None
    assert data["recent_breaking_changes"] == []
    assert len(data["hourly"]) == 24


def test_numbers_of_the_last_24_hours(client, endpoint, now):
    add_result(endpoint, now, response_time_ms=100)
    add_result(endpoint, now - timedelta(minutes=5), response_time_ms=300)
    add_result(endpoint, now - timedelta(hours=2), is_success=False, response_time_ms=None)
    add_result(endpoint, now - timedelta(hours=24), is_success=False)  # Too old

    data = client.get(URL).json()

    assert data["uptime_percent"] == 66.67
    # A timeout has no response time, so it is not in the average.
    assert data["average_response_time_ms"] == 200
    hourly = data["hourly"]
    assert hourly[0]["hour"] == "2030-01-09T16:00:00+05:30"
    assert hourly[-1] == {
        "hour": "2030-01-10T15:00:00+05:30",
        "passed": 2,
        "failed": 0,
        "average_response_time_ms": 200,
    }
    assert (hourly[-3]["failed"], hourly[-3]["average_response_time_ms"]) == (1, None)
    assert sum(hour["passed"] + hour["failed"] for hour in hourly) == 3


def test_down_counts_only_active_endpoints_with_an_open_incident(client, user, endpoint, now):
    Incident.objects.create(endpoint=endpoint, started_at=now, reason="500")
    Incident.objects.create(endpoint=endpoint, started_at=now, resolved_at=now, reason="500")
    paused = Endpoint.objects.create(user=user, name="P", url=endpoint.url, is_active=False)
    Incident.objects.create(endpoint=paused, started_at=now, reason="500")

    data = client.get(URL).json()

    assert (data["total_endpoints"], data["down_endpoints"]) == (2, 1)


def test_recent_breaking_changes(client, endpoint, fake_send):
    ImpactMapping.objects.create(
        endpoint=endpoint, module_name="Checkout page", field_path="price"
    )
    for data in ({"price": 1, "email": "a"}, {"email": None, "new": 1}):
        fake_send(200, data=data)
        check_endpoint(endpoint)

    (change,) = client.get(URL).json()["recent_breaking_changes"]

    assert (change["field_path"], change["change_type"]) == ("price", "removed")
    assert change["endpoint_name"] == "Products API"
    assert change["affected_modules"] == ["Checkout page"]


def test_filter_by_endpoint(client, user, endpoint, now):
    other = Endpoint.objects.create(user=user, name="Other", url=endpoint.url)
    add_result(endpoint, now)
    add_result(other, now, is_success=False)

    assert client.get(URL).json()["uptime_percent"] == 50
    assert client.get(URL, {"endpoint": endpoint.id}).json()["uptime_percent"] == 100
    for bad_id in ("abc", "", "-1", "999999", "9" * 30):
        assert client.get(URL, {"endpoint": bad_id}).status_code == 404


def test_data_of_other_users_is_not_counted(endpoint, now):
    add_result(endpoint, now)
    Incident.objects.create(endpoint=endpoint, started_at=now, reason="500")
    other = APIClient()
    other.force_authenticate(
        get_user_model().objects.create_user("b@example.com", "StrongPass123")
    )

    data = other.get(URL).json()

    assert data["total_endpoints"] == data["down_endpoints"] == 0
    assert data["uptime_percent"] is None
    assert other.get(URL, {"endpoint": endpoint.id}).status_code == 404
